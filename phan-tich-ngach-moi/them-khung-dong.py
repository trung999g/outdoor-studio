"""Thêm khung chuyển động cho mọi cảnh của ben-tuong (truyện thử nghiệm), mỗi bài khung_dong = 15."""
import json

M = {
    (1, 1): "The key turns in the lock and the door of 1307 swings open a little while Hanh tightens her grip on the suitcase handle",
    (1, 2): "Her eyes slide toward the sealed door at the far end and her three raised fingers tremble slightly",
    (1, 3): "Her prayer beads swing once and Hanh's gaze lifts to the paper notice on the door",
    (1, 4): "The green waveform on both monitors spikes and Hanh leans a little closer to the microphone",
    (1, 5): "Her lips stop humming and her eyelids tighten as the lamp light wavers",
    (1, 7): "Her gaze follows a faint line in the dust and she takes half a step back",
    (1, 8): "Steam curls up from the cup as Bac Tam's eyes drop to the whistle at his chest",
    (1, 9): "The recorder's red light turns on and Hanh lowers her hand from it slowly",
    (1, 11): "Her fist closes tighter and a fine ripple moves across the white wall near her fingers",
    (1, 12): "Her steps quicken and the phone screen glow brightens on her face",
    (1, 13): "Co Dieu's hand rises to cover her mouth as her eyes widen",
    (1, 14): "The second waveform on the monitor shifts one notch and Hanh's hand freezes on the mouse",
    (2, 1): "Vy's eyes widen and she presses the headphone cup closer to her ear",
    (2, 2): "Hanh's fingertip slides along the two waveforms while Vy's hand covers her mouth",
    (2, 3): "The elevator light flickers once and Vy's grip on Hanh's sleeve tightens",
    (2, 4): "The tape measure snaps back a few inches while Hanh's arms tighten across her chest",
    (2, 5): "Quang's knuckles knock a second time and Hanh flinches behind him",
    (2, 7): "The small lamp dims a little and Hanh's chest rises as she holds her breath",
    (2, 8): "Her hand presses harder over her ear and a pale ripple passes across the wall",
    (2, 10): "The cup slides a little further across the desk and Hanh's blanket slips from one shoulder",
    (2, 11): "Steam from the cup thins and Bac Tam's fingers close around the whistle",
    (2, 12): "He raises his head toward the ceiling and his pen stops mid-line",
    (2, 13): "Her hand presses harder on her throat and the microphone stand trembles slightly",
    (2, 14): "The torn paper notice flutters higher and the lock gives a visible click",
    (3, 1): "The headlamp beam sweeps across the sheeted furniture and a sheet corner stirs",
    (3, 2): "A puff of dust rises as the last page of the notebook is turned",
    (3, 3): "Her fingertips slide across the foam panel and her breathing mists in the cold air",
    (3, 4): "Co Dieu's prayer beads slide one bead through her fingers while her eyes glisten",
    (3, 5): "Her face tightens and the phone slips a little from her ear",
    (3, 7): "His head lowers a little more and his hand tightens around the whistle",
    (3, 8): "Her shoulders shake once and her palm presses flat on the white wall",
    (3, 9): "Her lips move without sound and her hand clenches harder on her throat",
    (3, 10): "A tear falls onto the sheet of paper and Vy's hand rises to her cheek",
    (3, 11): "The disc starts to spin in the old speaker and its amber light pulses",
    (3, 13): "The long-haired figure's head turns slowly a few degrees while the flashlight beam wavers",
    (3, 15): "Co Dieu's reaching hand trembles forward and Hanh's lunge stretches further",
    (4, 1): "Le's hand slides tighter on her throat and Co Dieu's mouth opens in silence",
    (4, 2): "The pen scratches a few more lines and Hanh's hand rests on the old woman's shoulder",
    (4, 3): "His headlamp beam moves along the line of handwriting and his lips part",
    (4, 4): "The phone screen dims and Hanh's pencil taps once against her lip",
    (4, 5): "Quang's pen finishes a line on the napkin while Vy leans closer",
    (4, 6): "The flashlight beam on his lap flickers and his eyes narrow toward the corridor",
    (4, 8): "The knock sends a faint ripple across the white wall and her shoulders jump",
    (4, 9): "A second muffled knock echoes from the cabinet and the window light brightens slightly",
    (4, 11): "More pale light drifts from her sleeves toward the door and her hair lifts gently",
    (4, 12): "Le's translucent hand rises toward Co Dieu's face as the tears fall",
    (4, 13): "Steam rises from the cup and a soft shaft of sunlight moves across the wall",
    (4, 14): "The incense smoke leans toward the wall as Bac Tam's knuckles knock a third time",
}

story = json.load(open("stories/ben-tuong.json", encoding="utf-8"))
for number, post in enumerate(story["posts"], 1):
    post["khung_dong"] = len(post["scenes"])
    for index, scene in enumerate(post["scenes"], 1):
        if (number, index) in M:
            scene["motion"] = M[(number, index)]
        assert scene.get("motion"), (number, index)
json.dump(story, open("stories/ben-tuong.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok", sum(len(p["scenes"]) for p in story["posts"]))
