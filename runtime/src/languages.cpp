// The languages of the game's text (ntr/languages.h).
#include <algorithm>
#include <cctype>
#include <system_error>

#include <ntr/languages.h>
#include <ntr/package.h>

namespace ntr {

namespace fs = std::filesystem;

namespace {

std::string lower(std::string s) {
    for (char& c : s) c = char(std::tolower(uint8_t(c)));
    return s;
}

}  // namespace

std::string GameLanguage::label() const {
    static const struct {
        const char *code, *name;
    } kNames[] = {{"pt-br", "Português (Brasil)"}, {"en", "English"}, {"es", "Español"},
                  {"fr", "Français"},              {"it", "Italiano"}, {"de", "Deutsch"}};
    for (const auto& n : kNames) {
        if (lower(code) == n.code) return n.name;
    }
    return code;
}

std::string original_language_label() { return L("Japanese (original)", "Japonês (original)"); }

std::vector<GameLanguage> game_languages(const std::string& root) {
    std::vector<GameLanguage> out;
    std::error_code ec;
    const std::string dir = root + "languages/";
    for (const auto& entry : fs::directory_iterator(fs_path(dir), ec)) {
        GameLanguage g;
        g.file = utf8_string(entry.path().filename());
        bool zip = lower(utf8_string(entry.path().extension())) == ".zip";
        if (g.file[0] == '.' || !(entry.is_directory(ec) || (zip && entry.is_regular_file(ec)))) continue;
        g.path = dir + g.file;
        ModPackage package;
        std::string error;
        std::vector<uint8_t> text;
        Config ini;
        if (!package.open(g.path, error)) {
            NTR_LOG("[languages] %s: %s\n", g.file.c_str(), error.c_str());
            continue;
        }
        const ModPackage::Entry* e = package.find("mod.ini");
        if (!e || !package.read(*e, text, error)) {
            NTR_LOG("[languages] %s: no mod.ini\n", g.file.c_str());
            continue;
        }
        ini_parse(std::string(text.begin(), text.end()), g.file + "/mod.ini", ini);
        g.code = ini.get("mod", "language");
        if (ini.get("mod", "type") != "translation" || g.code.empty()) {
            NTR_LOG("[languages] %s: not a translation (type and language in mod.ini)\n", g.file.c_str());
            continue;
        }
        g.mod = ini.get("mod", "name").empty() ? g.file : ini.get("mod", "name");
        g.version = ini.get("mod", "version");
        g.author = ini.get("mod", "author");
        g.description = ini.get("mod", "description");
        if (const ModPackage::Entry* s = package.find(kModSettingsFile); s && package.read(*s, text, error))
            mod_settings_parse(std::string(text.begin(), text.end()), g.settings, error);
        out.push_back(std::move(g));
    }
    // By code; of two packages of the same language, the newer one only.
    std::sort(out.begin(), out.end(), [](const GameLanguage& a, const GameLanguage& b) {
        std::string x = lower(a.code), y = lower(b.code);
        return x != y ? x < y : newer_version(a.version, b.version);
    });
    out.erase(std::unique(out.begin(), out.end(),
                          [](const GameLanguage& a, const GameLanguage& b) { return lower(a.code) == lower(b.code); }),
              out.end());
    return out;
}

std::string game_language(const Config& config) {
    std::string code = config.get("game", "language");
    return code.empty() ? kOriginalLanguage : code;
}

const GameLanguage* find_language(const std::vector<GameLanguage>& languages, const std::string& code) {
    for (const GameLanguage& g : languages) {
        if (lower(g.code) == lower(code)) return &g;
    }
    return nullptr;
}

bool newer_version(const std::string& a, const std::string& b) {
    size_t i = 0, j = 0;
    while (i < a.size() || j < b.size()) {
        size_t ei = a.find('.', i), ej = b.find('.', j);
        if (ei == std::string::npos) ei = a.size();
        if (ej == std::string::npos) ej = b.size();
        std::string x = i < a.size() ? a.substr(i, ei - i) : "0", y = j < b.size() ? b.substr(j, ej - j) : "0";
        auto number = [](const std::string& t) {
            return !t.empty() && t.size() <= 18 && t.find_first_not_of("0123456789") == std::string::npos;
        };
        bool numbers = number(x) && number(y);
        if (numbers ? std::stoull(x) != std::stoull(y) : x != y)
            return numbers ? std::stoull(x) > std::stoull(y) : x > y;
        i = ei + 1;
        j = ej + 1;
    }
    return false;
}

}  // namespace ntr
