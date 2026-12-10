#include "../infrared_app_i.h"
#include "common/infrared_scene_universal_common.h"

// Icons are reused from other categories; swap if dedicated art is added.
void infrared_scene_universal_fireplace_on_enter(void* context) {
    InfraredApp* infrared = context;
    ButtonPanel* button_panel = infrared->button_panel;
    InfraredBruteForce* brute_force = infrared->brute_force;

    infrared_brute_force_set_db_filename(brute_force, EXT_PATH("infrared/assets/fireplaces.ir"));
    button_panel_reserve(button_panel, 2, 3);
    uint32_t i = 0;
    button_panel_add_item(
        button_panel, i, 0, 0, 6, 24, &I_power_19x20, &I_power_hover_19x20,
        infrared_scene_universal_common_item_callback, context);
    button_panel_add_icon(button_panel, 4, 46, &I_power_text_24x5);
    infrared_brute_force_add_record(brute_force, i++, "Power");
    button_panel_add_item(
        button_panel, i, 1, 0, 39, 24, &I_mute_19x20, &I_mute_hover_19x20,
        infrared_scene_universal_common_item_callback, context);
    infrared_brute_force_add_record(brute_force, i++, "Flame");
    button_panel_add_item(
        button_panel, i, 1, 1, 37, 55, &I_volup_24x21, &I_volup_hover_24x21,
        infrared_scene_universal_common_item_callback, context);
    infrared_brute_force_add_record(brute_force, i++, "Temp_up");
    button_panel_add_item(
        button_panel, i, 1, 2, 37, 89, &I_voldown_24x21, &I_voldown_hover_24x21,
        infrared_scene_universal_common_item_callback, context);
    infrared_brute_force_add_record(brute_force, i++, "Temp_dn");
    button_panel_add_item(
        button_panel, i, 0, 1, 6, 58, &I_play_19x20, &I_play_hover_19x20,
        infrared_scene_universal_common_item_callback, context);
    infrared_brute_force_add_record(brute_force, i++, "Timer");

    button_panel_add_label(button_panel, 8, 11, FontPrimary, "Fireplace");
    infrared_scene_universal_common_on_enter(context);
}

bool infrared_scene_universal_fireplace_on_event(void* context, SceneManagerEvent event) {
    return infrared_scene_universal_common_on_event(context, event);
}

void infrared_scene_universal_fireplace_on_exit(void* context) {
    infrared_scene_universal_common_on_exit(context);
}