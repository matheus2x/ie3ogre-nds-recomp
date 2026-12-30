// The settings tab: the shared settings panel (ntr-ui) over boej.ini.
#include <SDL3/SDL.h>
#include <ntr/ui.h>

#include <system_error>

#include "launcher.h"

namespace launcher {

namespace {

ntr::Config g_config;

}  // namespace

void settings_load() {
    bool found = ntr::config_load(paths().config(), g_config);
    ntr::set_language(g_config);
    // The first time, the game's language is the system's when there is a translation to it.
    std::error_code ec;
    if (found || std::filesystem::exists(ntr::fs_path(paths().config()), ec) || languages().empty()) return;
    std::string pick;
    int count = 0;
    SDL_Locale** locales = SDL_GetPreferredLocales(&count);
    if (locales && count > 0 && locales[0]->language) {  // the first one: the system's own
        const std::string wanted = locales[0]->language;
        for (const ntr::GameLanguage& g : languages()) {
            if (g.code.substr(0, g.code.find('-')) == wanted) pick = g.code;
        }
    }
    SDL_free(locales);
    if (!pick.empty()) settings_set("game", "language", pick);
}

const std::vector<ntr::GameLanguage>& languages() {
    static const std::vector<ntr::GameLanguage> list = ntr::game_languages(paths().root);
    return list;
}

bool game_language_ui() {
    if (!ntr::ui::game_language_combo(g_config, languages())) return false;
    settings_set("game", "language", ntr::game_language(g_config));
    return true;
}

const ntr::Config& settings() { return g_config; }

void settings_set(const std::string& section, const std::string& key, const std::string& value) {
    g_config.set(section, key, value);
    if (!ntr::config_save(paths().config(), g_config)) NTR_LOG("[launcher] cannot write %s\n", paths().config().c_str());
}

bool settings_capturing() { return ntr::ui::capturing(); }

void settings_event(const SDL_Event& ev) { ntr::ui::capture_event(ev); }

void settings_ui() {
    ntr::ui::SettingsOptions options;
    options.mods = mods_settings_list();
    options.languages = languages();
    options.active_language = running_language();
    ntr::ui::settings_panel(g_config, paths().config(), options);
}

}  // namespace launcher
