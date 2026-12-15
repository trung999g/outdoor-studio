import { createClient } from 'npm:@supabase/supabase-js@2.57.0';
const SUPABASE_URL=Deno.env.get('SUPABASE_URL')||'';
const SERVICE=Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')||'';
const ENC=Deno.env.get('SOCIAL_TOKEN_ENCRYPTION_KEY')||'';
const SITE='https://outdoor-studio.onrender.com';
const db=createClient(SUPABASE_URL,SERVICE,{auth:{autoRefreshToken:false,persistSession:false}});
const textEncoder=new TextEncoder();
const b64=(bytes:Uint8Array)=>btoa(String.fromCharCode(...bytes)).replaceAll('+','-').replaceAll('/','_').replace(/=+$/,'');
const unb64=(str:string)=>Uint8Array.from(atob(str.replaceAll('-','+').replaceAll('_','/')),c=>c.charCodeAt(0));
const result=(body:unknown,status=200,headers:Record<string,string>={})=>new Response(JSON.stringify(body),{status,headers:{'Content-Type':'application/json','Access-Control-Allow-Origin':SITE,'Access-Control-Allow-Headers':'authorization,content-type,apikey','Vary':'Origin',...headers}});
async function sha(str:string){return b64(new Uint8Array(await crypto.subtle.digest('SHA-256',textEncoder.encode(str))))}
async function encrypt(obj:unknown){
 const key=unb64(ENC);if(key.length!==32)throw Error('Encryption key must be base64url encoded 32 bytes');
 const k=await crypto.subtle.importKey('raw',key,{name:'AES-GCM'},false,['encrypt']);
 const iv=crypto.getRandomValues(new Uint8Array(12));
 const bytes=new Uint8Array(await crypto.subtle.encrypt({name:'AES-GCM',iv},k,textEncoder.encode(JSON.stringify(obj))));
 return b64(iv)+'.'+b64(bytes);
}

async function decryptToken(ciphertext:string){
 const [ivEncoded,dataEncoded]=ciphertext.split('.');
 const keyBytes=unb64(ENC);
 if(keyBytes.length!==32) throw Error('Invalid encryption key');
 const cryptoKey=await crypto.subtle.importKey('raw',keyBytes,{name:'AES-GCM'},false,['decrypt']);
 const plain=await crypto.subtle.decrypt({name:'AES-GCM',iv:unb64(ivEncoded)},cryptoKey,unb64(dataEncoded));
 return JSON.parse(new TextDecoder().decode(plain));
}
async function fetchYouTubeChannel(accessToken:string){
 const response=await fetch('https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true',{
  headers:{'Authorization':'Bearer '+accessToken}
 });
 // Google channels.list supports mine=true; do not use an id with mine.
 if(!response.ok) throw Error('YouTube channel lookup HTTP '+response.status);
 const data=await response.json();
 const channel=data.items?.[0];
 if(!channel?.id||!channel?.snippet?.title) throw Error('No YouTube channel found for this Google account');
 const picture=channel.snippet.thumbnails?.default?.url||channel.snippet.thumbnails?.medium?.url||null;
 return {channel_id:channel.id,channel_title:channel.snippet.title,channel_thumbnail_url:picture,channel_url:'https://www.youtube.com/channel/'+encodeURIComponent(channel.id)};
}
async function getChannelWithToken(ownerId:string,encrypted:string,expiry:string|null){
 let token=await decryptToken(encrypted);
 if(!token.access_token) throw Error('Missing YouTube access token');
 if(expiry&&Date.parse(expiry)<Date.now()+120000){
  if(!token.refresh_token) throw Error('YouTube refresh token not available; reconnect');
  const refresh=new URLSearchParams({client_id:Deno.env.get('GOOGLE_YOUTUBE_CLIENT_ID')||'',client_secret:Deno.env.get('GOOGLE_YOUTUBE_CLIENT_SECRET')||'',refresh_token:token.refresh_token,grant_type:'refresh_token'});
  const response=await fetch('https://oauth2.googleapis.com/token',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:refresh});
  if(!response.ok) throw Error('Could not refresh YouTube OAuth token');
  const next=await response.json();
  token={...token,...next,refresh_token:token.refresh_token};
  const {error}=await db.from('social_oauth_tokens').update({
   encrypted_token:await encrypt(token),expires_at:new Date(Date.now()+Number(next.expires_in||3600)*1000).toISOString(),updated_at:new Date().toISOString()
  }).eq('owner_id',ownerId).eq('platform','youtube');
  if(error) throw Error('Cannot save refreshed token');
 }
 return await fetchYouTubeChannel(token.access_token);
}

async function getOwner(req:Request){
 const token=/^Bearer (.+)$/i.exec(req.headers.get('Authorization')||'')?.[1];
 if(!token)return null;
 const client=createClient(SUPABASE_URL,Deno.env.get('SUPABASE_ANON_KEY')||'',{auth:{persistSession:false,autoRefreshToken:false}});
 const {data,error}=await client.auth.getUser(token);return error?null:data.user;
}
const params={
 youtube:{id:'GOOGLE_YOUTUBE_CLIENT_ID',secret:'GOOGLE_YOUTUBE_CLIENT_SECRET',authorize:'https://accounts.google.com/o/oauth2/v2/auth',token:'https://oauth2.googleapis.com/token',scope:'https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly https://www.googleapis.com/auth/yt-analytics.readonly'},
 tiktok:{id:'TIKTOK_CLIENT_KEY',secret:'TIKTOK_CLIENT_SECRET',authorize:'https://www.tiktok.com/v2/auth/authorize/',token:'https://open.tiktokapis.com/v2/oauth/token/',// Request only scopes approved for the app: TikTok rejects the whole login otherwise.
  // Direct posting also needs video.publish; set TIKTOK_SCOPES once the app has it.
  scope:Deno.env.get('TIKTOK_SCOPES')||'user.info.basic,video.list,video.upload'}
} as const;
const callback=SUPABASE_URL+'/functions/v1/social-oauth/callback';
Deno.serve(async(req:Request)=>{
 if(req.method==='OPTIONS')return new Response(null,{status:204,headers:{'Access-Control-Allow-Origin':SITE,'Access-Control-Allow-Headers':'authorization,content-type,apikey','Access-Control-Allow-Methods':'GET,POST,OPTIONS'}});
 const u=new URL(req.url),part=u.pathname.split('/').filter(Boolean).at(-1);
 try{
  if(!SUPABASE_URL||!SERVICE)return result({error:'Supabase server environment unavailable'},503);
  if(part==='start' && req.method==='POST'){
   const owner=await getOwner(req);if(!owner)return result({error:'Login required'},401);
   const input=await req.json().catch(()=>({}));const platform=input.platform as 'youtube'|'tiktok';const cfg=params[platform];
   if(!cfg)return result({error:'Invalid platform'},400);
   const clientId=Deno.env.get(cfg.id),clientSecret=Deno.env.get(cfg.secret);
   if(!clientId||!clientSecret||!ENC)return result({error:'setup_required',platform,missing:[!clientId?cfg.id:null,!clientSecret?cfg.secret:null,!ENC?'SOCIAL_TOKEN_ENCRYPTION_KEY':null].filter(Boolean)},503);
   const state=b64(crypto.getRandomValues(new Uint8Array(32)));
   const {error}=await db.from('social_oauth_states').insert({state_hash:await sha(state),owner_id:owner.id,platform,expires_at:new Date(Date.now()+600000).toISOString()});
   if(error)throw error;
   const url=new URL(cfg.authorize);
   if(platform==='youtube'){url.searchParams.set('client_id',clientId);url.searchParams.set('redirect_uri',callback);url.searchParams.set('response_type','code');url.searchParams.set('scope',cfg.scope);url.searchParams.set('state',state);url.searchParams.set('access_type','offline');url.searchParams.set('prompt','consent')}
   else{url.searchParams.set('client_key',clientId);url.searchParams.set('redirect_uri',callback);url.searchParams.set('response_type','code');url.searchParams.set('scope',cfg.scope);url.searchParams.set('state',state)}
   return result({authorization_url:url.toString()});
  }
  if(part==='profile' && req.method==='POST'){
   const owner=await getOwner(req);if(!owner)return result({error:'Login required'},401);
   const {data:credential,error:credentialError}=await db.from('social_oauth_tokens')
    .select('encrypted_token,expires_at').eq('owner_id',owner.id).eq('platform','youtube').maybeSingle();
   if(credentialError)throw credentialError;
   if(!credential)return result({connected:false,error:'No YouTube OAuth connection'},404);
   try{
    const channel=await getChannelWithToken(owner.id,credential.encrypted_token,credential.expires_at);
    const {error:updateError}=await db.from('social_publish_settings').update({...channel,channel_verified_at:new Date().toISOString()})
      .eq('owner_id',owner.id).eq('platform','youtube');
    if(updateError)throw updateError;
    return result({connected:true,...channel});
   }catch(error){
    console.error('YouTube profile verification error:',error instanceof Error?error.message:'unknown');
    return result({connected:true,profile_verified:false,error:'Could not fetch channel profile. Reconnect OAuth if permissions have expired.'},502);
   }
  }
  if(part==='callback' && req.method==='GET'){
   const state=u.searchParams.get('state')||'',code=u.searchParams.get('code')||'';
   if(!state||!code)return Response.redirect(SITE+'/social.html?oauth=failed',302);
   const hash=await sha(state);
   const {data:row}=await db.from('social_oauth_states').select('*').eq('state_hash',hash).maybeSingle();
   if(!row || Date.parse(row.expires_at)<Date.now())return Response.redirect(SITE+'/social.html?oauth=expired',302);
   const {data:claimed,error:removeError}=await db.from('social_oauth_states').delete().eq('state_hash',hash).select('owner_id,platform').maybeSingle();
   if(removeError||!claimed)return Response.redirect(SITE+'/social.html?oauth=used',302);
   const cfg=params[claimed.platform as 'youtube'|'tiktok'];if(!cfg)return result({error:'Bad provider'},400);
   const form=new URLSearchParams();
   if(claimed.platform==='youtube'){form.set('code',code);form.set('client_id',Deno.env.get(cfg.id)||'');form.set('client_secret',Deno.env.get(cfg.secret)||'');form.set('grant_type','authorization_code');form.set('redirect_uri',callback)}
   else{form.set('client_key',Deno.env.get(cfg.id)||'');form.set('client_secret',Deno.env.get(cfg.secret)||'');form.set('code',code);form.set('grant_type','authorization_code');form.set('redirect_uri',callback)}
   const response=await fetch(cfg.token,{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:form});
   const token=await response.json();if(!response.ok || !token.access_token){console.error('OAuth token exchange failed',claimed.platform,response.status);return Response.redirect(SITE+'/social.html?oauth=token_failed',302)}
   const encrypted=await encrypt(token);
   const expire=token.expires_in?new Date(Date.now()+Number(token.expires_in)*1000).toISOString():null;
   const {error:saveError}=await db.from('social_oauth_tokens').upsert({owner_id:claimed.owner_id,platform:claimed.platform,encrypted_token:encrypted,expires_at:expire,platform_user_id:token.open_id||null,scopes:token.scope||null,updated_at:new Date().toISOString()});
   if(saveError)throw saveError;
   let profile={};
   if(claimed.platform==='youtube'){
    try{profile=await fetchYouTubeChannel(token.access_token)}
    catch(err){console.error('YouTube channel lookup after OAuth:',err instanceof Error?err.message:'unknown')}
   }else{
    try{
     const endpoint='https://open.tiktokapis.com/v2/user/info/?fields=open_id,display_name';
     const profileResponse=await fetch(endpoint,{headers:{Authorization:'Bearer '+token.access_token}});
     const responseBody=await profileResponse.json();
     const account=responseBody?.data?.user;
     if(profileResponse.ok&&responseBody?.error?.code==='ok'&&account?.open_id===token.open_id&&typeof account?.display_name==='string'){
      profile={channel_title:account.display_name,channel_verified_at:new Date().toISOString()};
     }else{
      profile={channel_title:null,channel_verified_at:null};
     }
    }catch{
     profile={channel_title:null,channel_verified_at:null};
    }
   }
   const {error:settingsError}=await db.from('social_publish_settings').upsert({owner_id:claimed.owner_id,platform:claimed.platform,connection_status:'connected',enabled:false,require_approval:true,...profile},{onConflict:'owner_id,platform'});
   if(settingsError)throw settingsError;
   return Response.redirect(SITE+'/social.html?oauth=connected&platform='+claimed.platform,302);
  }
  return result({error:'Not found'},404);
 }catch(err){console.error('Social OAuth handler error',err instanceof Error?err.message:String(err));return result({error:'Social OAuth request failed'},500)}
});
