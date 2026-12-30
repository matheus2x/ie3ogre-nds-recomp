// Tests of ntr/savefile.h, compiled and run by tools/tests/test_savefile.py. The argument is an
// empty folder to work in.
#include <ntr/common.h>
#include <ntr/savedata.h>
#include <ntr/savefile.h>

#include <cstdarg>
#include <cstring>
#include <fstream>
#include <iterator>

namespace fs = std::filesystem;
using Bytes = std::vector<uint8_t>;

namespace ntr {
void log_printf(const char* fmt, ...) {
    va_list args;
    va_start(args, fmt);
    std::vprintf(fmt, args);
    va_end(args);
}
}  // namespace ntr

static int g_failures = 0;
#define CHECK(x) \
    do { \
        if (!(x)) { \
            std::printf("FAILED line %d: %s\n", __LINE__, #x); \
            g_failures++; \
        } \
    } while (0)

// The least that counts as a save with a game in it: the signature and data after the first 0x80
// bytes (it decrypts to another schema version). `mark` tells one from another.
static Bytes game(uint8_t mark) {
    Bytes b(ntr::kSaveDataSize, mark);
    std::memcpy(b.data() + 4, "INAZUMA_ELEVEN3", 16);
    return b;
}

static Bytes read(const fs::path& p) {
    std::ifstream in(p, std::ios::binary);
    return Bytes(std::istreambuf_iterator<char>(in), {});
}

static void put(const fs::path& p, const Bytes& b) {
    std::ofstream(p, std::ios::binary).write(reinterpret_cast<const char*>(b.data()), std::streamsize(b.size()));
}

int main(int argc, char** argv) {
    if (argc != 2) return 2;
    const fs::path root = argv[1];
    const Bytes a = game(1), b = game(2), c = game(3), blank(ntr::kSaveDataSize, 0xFF);
    std::string error;
    auto fresh = [&](const char* name) {
        fs::create_directories(root / name);
        return root / name / "x-1.sav";
    };
    auto write = [&](ntr::SaveFile& f, const Bytes& data) { return f.write(data.data(), data.size(), error); };
    CHECK(ntr::has_saved_game(ntr::read_save_data(a.data(), a.size())));
    CHECK(!ntr::has_saved_game(ntr::read_save_data(blank.data(), blank.size())));

    {  // a new game: the folder is made, and there is nothing to back up
        const fs::path save = root / "new" / "saves" / "x-1.sav", bak = ntr::save_backup_path(save);
        ntr::SaveFile f;
        CHECK(!f.open(save));
        CHECK(write(f, a) && write(f, b));
        CHECK(read(save) == b && !fs::exists(bak));
    }
    {  // the backup is the save from before the session, not an earlier write of the same one
        const fs::path save = fresh("session"), bak = ntr::save_backup_path(save);
        put(save, a);
        const auto time = fs::last_write_time(save) - std::chrono::hours(24);
        fs::last_write_time(save, time);
        ntr::SaveFile f;
        CHECK(f.open(save) && f.original() == a);
        CHECK(!fs::exists(bak));  // only at the first write
        CHECK(write(f, b) && write(f, c));
        CHECK(read(save) == c && read(bak) == a);
        CHECK(fs::last_write_time(bak) == time);
        ntr::SaveFile next;  // the next session
        CHECK(next.open(save) && write(next, b));
        CHECK(read(save) == b && read(bak) == c);
    }
    {  // a save without a game in it, or cut short, does not replace a good backup
        const fs::path save = fresh("damaged"), bak = ntr::save_backup_path(save);
        for (const Bytes& bad : {blank, Bytes(a.begin(), a.begin() + 1000), Bytes()}) {
            put(save, bad);
            put(bak, a);
            ntr::SaveFile f;
            f.open(save);
            CHECK(write(f, b));
            CHECK(read(save) == b && read(bak) == a);
        }
    }
    {  // the temporary file cannot be made: the save stays, and the next write works
        const fs::path save = fresh("blocked"), tmp = root / "blocked" / "x-1.sav.tmp";
        put(save, a);
        fs::create_directories(tmp / "in the way");
        ntr::SaveFile f;
        CHECK(f.open(save));
        error.clear();
        CHECK(!write(f, b) && !error.empty());
        CHECK(read(save) == a);
        fs::remove_all(tmp);
        CHECK(write(f, b) && read(save) == b && read(ntr::save_backup_path(save)) == a);
    }
    {  // the backup cannot be written: the save is, and the backup is still the original later
        const fs::path save = fresh("no-backup"), bak = ntr::save_backup_path(save), tmp = root / "no-backup" / "x-1.sav.bak.tmp";
        put(save, a);
        fs::create_directories(tmp / "in the way");
        ntr::SaveFile f;
        CHECK(f.open(save));
        CHECK(write(f, b) && read(save) == b && !fs::exists(bak));
        fs::remove_all(tmp);
        CHECK(write(f, c) && read(save) == c && read(bak) == a);
    }
    {  // the rename fails (a folder in the save's place): no temporary file is left
        const fs::path target = root / "rename" / "x-1.sav";
        fs::create_directories(target / "in the way");
        CHECK(!ntr::write_file_safely(target, a.data(), a.size(), false, error));
        CHECK(!fs::exists(root / "rename" / "x-1.sav.tmp"));
    }
#ifdef __linux__
    {  // a full disk: the temporary file opens, and the write fails
        const fs::path save = fresh("full");
        put(save, a);
        for (bool small : {false, true}) {  // small: it fits the buffer, so only the flush fails
            fs::create_symlink("/dev/full", root / "full" / "x-1.sav.tmp");
            CHECK(!ntr::write_file_safely(save, b.data(), small ? 16 : b.size(), false, error));
            CHECK(error.find(std::strerror(ENOSPC)) != std::string::npos);
            CHECK(read(save) == a && !fs::exists(fs::symlink_status(root / "full" / "x-1.sav.tmp")));
        }
    }
#endif
    {  // restoring swaps the two, dates included, so a second time undoes it
        const fs::path save = fresh("restore"), bak = ntr::save_backup_path(save);
        put(save, b);
        put(bak, a);
        const auto old_time = fs::last_write_time(bak) - std::chrono::hours(24);
        fs::last_write_time(bak, old_time);
        CHECK(ntr::restore_save_backup(save, error));
        CHECK(read(save) == a && read(bak) == b && fs::last_write_time(save) == old_time);
        CHECK(ntr::restore_save_backup(save, error));
        CHECK(read(save) == b && read(bak) == a && fs::last_write_time(bak) == old_time);
        put(save, blank);  // a damaged save is not worth keeping
        CHECK(ntr::restore_save_backup(save, error));
        CHECK(read(save) == a && read(bak) == a);
        fs::remove(save);
        CHECK(ntr::restore_save_backup(save, error) && read(save) == a);
        put(save, b);
        put(bak, blank);  // nothing to restore
        CHECK(!ntr::restore_save_backup(save, error) && read(save) == b);
        fs::remove(bak);
        CHECK(!ntr::restore_save_backup(save, error) && read(save) == b);
    }
    {  // the replaced save cannot be kept: nothing changes
        const fs::path save = fresh("restore-blocked"), bak = ntr::save_backup_path(save);
        put(save, b);
        put(bak, a);
        fs::create_directories(root / "restore-blocked" / "x-1.sav.bak.tmp" / "in the way");
        CHECK(!ntr::restore_save_backup(save, error));
        CHECK(read(save) == b && read(bak) == a);
    }
    std::printf("%d failures\n", g_failures);
    return g_failures != 0;
}
