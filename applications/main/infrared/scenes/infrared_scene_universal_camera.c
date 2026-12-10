#include "../infrared_app_i.h"
#include "common/infrared_scene_universal_common.h"

// Icons are reused from other categories; swap if dedicated art is added.
void infrared_scene_universal_camera_on_enter(void* context) {
    InfraredApp* infrared = context;
    ButtonPanel* button_panel = infrared->button_panel;
    InfraredBruteForce* brute_force = infrared->brute_force;

    infrared_brute_force_set_db_filename(brute_force, EXT_PATH("infrared/assets/cameras.ir"));
    button_panel_reserve(button_panel, 2, 2);
    uint32_t i = 0;
    button_panel_add_item(
        button_panel, i, 0, 0, 6, 24, &I_power_19x20, &I_power_hover_19x20,
        infrared_scene_universal_common_item_callback, context);
    infrared_brute_force_add_record(brute_force, i++, "Shutter");
    button_panel_add_item(
        button_panel, i, 1, 1, 37, 55, &I_volup_24x21, &I_volup_hover_24x21,
        infrared_scene_universal_common_item_callback, context);
    infrared_brute_force_add_record(brute_force, i++, "Zoom_in");
    button_panel_add_item(
        button_panel, i, 0, 1, 6, 55, &I_voldown_24x21, &I_voldown_hover_24x21,
        infrared_scene_universal_common_item_callback, context);
    infrared_brute_force_add_record(brute_force, i++, "Zoom_out");

    button_panel_add_label(button_panel, 10, 11, FontPrimary, "Camera");
    infrared_scene_universal_common_on_enter(context);
}

bool infrared_scene_universal_camera_on_event(void* context, SceneManagerEvent event) {
    return infrared_scene_universal_common_on_event(context, event);
}

void infrared_scene_universal_camera_on_exit(void* context) {
    infrared_scene_universal_common_on_exit(context);
}