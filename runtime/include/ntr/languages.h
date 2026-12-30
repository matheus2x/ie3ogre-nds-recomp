// The language of the game's text ([game] language in boej.ini), not to be confused with the
// launcher's own ([ui] language). The official translations come with the release in
// languages/ next to the executable, one folder or .zip each: the package tools/translate.py
// makes (type = translation in mod.ini, patches only), in the format of a mod. The game lays
// the chosen one over the cartridge before the mods (runtime/src/mods.cpp), so any mod works on
// top of any language.
#pragma once

#include <string>
#include <vector>

#include <ntr/common.h>
#include <ntr/mod_settings.h>

namespace ntr {

constexpr const char* kOriginalLanguage = "ja";  // the game as it is, without a package

struct GameLanguage {
    std::string code;  // "pt-BR": language in its mod.ini, the value of [game] language
    std::string path;  // the folder or .zip
    std::string file;  // its name in languages/
    std::string mod, version, author, description;  // as in its mod.ini
    std::vector<ModSetting> settings;  // its options (the HD font), kept under `mod` as a mod's are

    std::string label() const;  // the language's own name, "Português (Brasil)"
};

// The translations in <root>/languages/, by code. `root` ends with a separator.
std::vector<GameLanguage> game_languages(const std::string& root);
// The code chosen in the settings, kOriginalLanguage for none. The code may have no package.
std::string game_language(const Config& config);
const GameLanguage* find_language(const std::vector<GameLanguage>& languages, const std::string& code);
// "日本語" is not in the interface's font: "Japanese (original)".
std::string original_language_label();

// "1.10" is newer than "1.9": the numbers between dots compare as numbers.
bool newer_version(const std::string& a, const std::string& b);

}  // namespace ntr
