// ARM7 card service (PXI tag 11), high level: backup (save) memory backed by a file.
//
// Protocol (NitroSDK card_common): the ARM9 first sends request 0 followed by the
// address of a shared CARDiCommandArg (0x60 bytes). Each later word is a request id;
// its parameters are in the shared block (+0x0C src, +0x10 dst, +0x14 len) and the
// ARM7 writes the result to +0x00, then replies on tag 11 with the error bit set.
#include <algorithm>
#include <cstdlib>
#include <filesystem>
#include <vector>

#include <ntr/runtime.h>
#include <ntr/savefile.h>

#include "pxi.h"
#include "runtime.h"

namespace ntr {

namespace {

enum Request : uint32_t {
    REQ_INIT = 0,
    REQ_IDENTIFY = 2,
    REQ_READ_ID = 3,
    REQ_READ_BACKUP = 6,
    REQ_WRITE_BACKUP = 7,
    REQ_PROGRAM_BACKUP = 8,
    REQ_VERIFY_BACKUP = 9,
    REQ_ERASE_PAGE = 10,
    REQ_ERASE_SECTOR = 11,
    REQ_ERASE_CHIP = 12,
    REQ_READ_STATUS = 13,
    REQ_WRITE_STATUS = 14,
};

enum Result : uint32_t { RESULT_SUCCESS = 0, RESULT_UNSUPPORTED = 3 };

constexpr uint32_t kSaveSize = 64u << 10;  // EEPROM 512 Kbit (CARD_IdentifyBackup(0x1001))

uint32_t g_shared = 0;
bool g_expect_pointer = false;
std::vector<uint8_t> g_save(kSaveSize, 0xFF);
std::filesystem::path g_save_path;
SaveFile g_file;

// A write that failed (full disk, file locked by another program) is tried again on its own: the
// save file still has the previous save, and g_save what the game wrote.
constexpr int kFirstRetry = 30, kNextRetry = 300;  // frames
bool g_unsaved = false;     // g_save is not in the file
bool g_game_wrote = false;  // ... and holds a save of the game, not only an erase
bool g_warn = false;        // a retry failed too: the player is told
int g_retry_in = 0;

// Writes the save file. `game_wrote`: the game saved (it also erases before writing).
bool save_flush(bool game_wrote) {
    if (g_save_path.empty()) return true;
    g_game_wrote |= game_wrote;
    std::string error;
    if (!g_file.write(g_save.data(), g_save.size(), error)) {
        if (!g_unsaved) {
            NTR_LOG("[card] the game's save was not written, the previous one stays: %s\n", error.c_str());
            session_event("o save do jogo não foi gravado: %s", error.c_str());
        }
        g_unsaved = true;
        g_retry_in = g_warn ? kNextRetry : kFirstRetry;
        return false;
    }
    if (g_unsaved) NTR_LOG("[card] the game's save was written after all\n");
    g_unsaved = g_warn = false;
    if (g_game_wrote) {
        session_game_saved();
        achievements_game_saved();
    }
    g_game_wrote = false;
    return true;
}

uint32_t handle(uint32_t req) {
    uint32_t src = rd32(g_shared + 0x0C), dst = rd32(g_shared + 0x10), len = rd32(g_shared + 0x14);
    switch (req) {
        case REQ_IDENTIFY:
        case REQ_READ_STATUS:
        case REQ_WRITE_STATUS:
            return RESULT_SUCCESS;
        case REQ_READ_BACKUP:
            for (uint32_t i = 0; i < len; i++) wr8(dst + i, g_save[(src + i) % kSaveSize]);
            return RESULT_SUCCESS;
        case REQ_WRITE_BACKUP:
        case REQ_PROGRAM_BACKUP:
            for (uint32_t i = 0; i < len; i++) g_save[(dst + i) % kSaveSize] = rd8(src + i);
            save_flush(true);
            return RESULT_SUCCESS;
        case REQ_VERIFY_BACKUP:
            for (uint32_t i = 0; i < len; i++) {
                if (g_save[(dst + i) % kSaveSize] != rd8(src + i)) return 5;  // CARD_RESULT_ERROR
            }
            return RESULT_SUCCESS;
        case REQ_ERASE_PAGE:
        case REQ_ERASE_SECTOR:
            for (uint32_t i = 0; i < len; i++) g_save[(dst + i) % kSaveSize] = 0xFF;
            save_flush(false);
            return RESULT_SUCCESS;
        case REQ_ERASE_CHIP:
            std::fill(g_save.begin(), g_save.end(), 0xFF);
            save_flush(false);
            return RESULT_SUCCESS;
        default:
            NTR_LOG("[card] unsupported request %u\n", req);
            return RESULT_UNSUPPORTED;
    }
}

void on_word(uint32_t data, bool) {
    if (g_expect_pointer) {
        g_shared = data;
        g_expect_pointer = false;
        wr32(g_shared, RESULT_SUCCESS);
        pxi_reply(11, 0, true);
        return;
    }
    if (data == REQ_INIT) {
        g_expect_pointer = true;
        return;
    }
    uint32_t result = handle(data);
    if (std::getenv("NTR_LOG_CARD")) {
        NTR_LOG("[card] request %u src %08X dst %08X len %X -> %u\n", data, rd32(g_shared + 0x0C),
                rd32(g_shared + 0x10), rd32(g_shared + 0x14), result);
    }
    wr32(g_shared, result);
    pxi_reply(11, data, true);
}

}  // namespace

// The backup memory (the game's own save) is left out: loading a savestate never takes
// the player's save back to an older one.
void card_state(StateIo& io) {
    io.section("CARD");
    io.value(g_shared);
    io.value(g_expect_pointer);
}

void arm7_card_init(const std::string& save_path) {
    if (save_path.empty()) {
        // saves/<[game] save> next to the executable (boej.sav unless the launcher
        // chose another). Older builds used saves/boej.sav in the current directory; a
        // save found only there is copied over once.
        std::string name = host_config().get("game", "save");
        if (name.empty() || name == "." || name == ".." || name.find_first_of("/\\:") != std::string::npos) {
            if (!name.empty()) NTR_LOG("[card] [game] save = %s is not a file name in saves/: using boej.sav\n", name.c_str());
            name = "boej.sav";
        }
        std::string base = host_base_path();
        g_save_path = fs_path(base.empty() ? "." : base) / "saves" / fs_path(name);
        std::filesystem::path old = std::filesystem::path("saves") / "boej.sav";
        std::error_code ec;
        if (name == "boej.sav" && !std::filesystem::exists(g_save_path, ec) && std::filesystem::exists(old, ec)) {
            std::filesystem::create_directories(g_save_path.parent_path(), ec);
            std::filesystem::copy_file(old, g_save_path, ec);
            NTR_LOG("[card] copied the save from %s\n", utf8_string(std::filesystem::absolute(old, ec)).c_str());
        }
    } else {
        g_save_path = fs_path(save_path);
    }
    std::string shown = utf8_string(g_save_path);
    const bool loaded = g_file.open(g_save_path);
    if (loaded) {
        const std::vector<uint8_t>& data = g_file.original();
        std::copy_n(data.begin(), std::min(data.size(), g_save.size()), g_save.begin());
        NTR_LOG("[card] loaded save %s\n", shown.c_str());
        std::error_code ec;
        std::filesystem::path relative = std::filesystem::relative(g_save_path, fs_path(host_base_path()), ec);
        bool inside = !ec && !relative.empty() && relative.begin()->string() != "..";
        session_info("save", inside ? utf8_string(relative) : shown);
    } else {
        NTR_LOG("[card] no save at %s: new game\n", shown.c_str());
        session_info("save", "jogo novo");
    }
    replay_initial_save(g_save, loaded);
    achievements_init(utf8_string(g_save_path));
    pxi_register_service(11, on_word);
}

void card_frame() {
    if (!g_unsaved || --g_retry_in > 0) return;
    if (!save_flush(false)) {
        g_warn = true;
        g_retry_in = kNextRetry;
    }
}

void card_flush() {
    if (g_unsaved && !save_flush(false)) NTR_LOG("[card] closing without the game's last save\n");
}

bool card_save_failing() { return g_warn; }

const std::vector<uint8_t>& card_save_data() { return g_save; }

}  // namespace ntr
