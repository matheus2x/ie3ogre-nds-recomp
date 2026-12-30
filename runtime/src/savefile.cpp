#include <ntr/savefile.h>

#include <cerrno>
#include <cstring>
#include <system_error>

#ifdef _WIN32
#include <io.h>
#else
#include <unistd.h>
#endif

#include <ntr/common.h>
#include <ntr/savedata.h>

namespace fs = std::filesystem;

namespace ntr {

namespace {

bool read_file(const fs::path& path, std::vector<uint8_t>& data) {
    data.clear();
    FILE* f = open_file(path, "rb");
    if (!f) return false;
    uint8_t buffer[0x4000];
    size_t got;
    while ((got = std::fread(buffer, 1, sizeof buffer, f)) > 0) data.insert(data.end(), buffer, buffer + got);
    bool ok = !std::ferror(f);
    std::fclose(f);
    if (!ok) data.clear();
    return ok;
}

bool sync_file(FILE* f) {
#ifdef _WIN32
    return _commit(_fileno(f)) == 0;
#else
    return fsync(fileno(f)) == 0;
#endif
}

bool holds_game(const std::vector<uint8_t>& data) { return has_saved_game(read_save_data(data.data(), data.size())); }

}  // namespace

bool write_file_safely(const fs::path& path, const uint8_t* data, size_t size, bool sync, std::string& error) {
    fs::path tmp = path;
    tmp += ".tmp";
    int code = 0;  // the first error
    auto check = [&](bool ok) {
        if (!ok && !code) code = errno ? errno : EIO;
    };
    errno = 0;
    FILE* f = open_file(tmp, "wb");
    if (!f) {
        error = "cannot create " + utf8_string(tmp) + ": " + std::strerror(errno);
        return false;
    }
    check(std::fwrite(data, 1, size, f) == size);
    check(std::fflush(f) == 0);
    if (sync && !code) check(sync_file(f));
    check(std::fclose(f) == 0);  // some file systems only report a full disk here
    std::error_code ec;
    if (code) {
        error = "cannot write " + utf8_string(tmp) + ": " + std::strerror(code);
    } else {
        fs::rename(tmp, path, ec);
        if (!ec) return true;
        error = "cannot replace " + utf8_string(path) + ": " + ec.message();
    }
    fs::remove(tmp, ec);
    return false;
}

fs::path save_backup_path(const fs::path& save) {
    fs::path backup = save;
    backup += ".bak";
    return backup;
}

bool SaveFile::open(const fs::path& path) {
    *this = SaveFile();
    path_ = path;
    if (!read_file(path_, original_)) return false;
    std::error_code ec;
    original_time_ = fs::last_write_time(path_, ec);
    has_time_ = !ec;
    return true;
}

void SaveFile::back_up() {
    // Nothing read at the start: perhaps the file was locked then.
    if (original_.empty() && !written_) open(fs::path(path_));
    if (!holds_game(original_)) {
        backup_pending_ = false;
        return;
    }
    fs::path backup = save_backup_path(path_);
    std::string error;
    if (!write_file_safely(backup, original_.data(), original_.size(), true, error)) {
        if (!backup_error_logged_) NTR_LOG("[save] no backup: %s\n", error.c_str());
        backup_error_logged_ = true;
        return;
    }
    std::error_code ec;
    if (has_time_) fs::last_write_time(backup, original_time_, ec);  // when that game was saved
    backup_pending_ = false;
    NTR_LOG("[save] the save from before this session is in %s\n", utf8_string(backup).c_str());
}

bool SaveFile::write(const uint8_t* data, size_t size, std::string& error) {
    std::error_code ec;
    fs::create_directories(path_.parent_path(), ec);  // a failure shows when the file is created
    if (backup_pending_) back_up();
    if (!write_file_safely(path_, data, size, false, error)) return false;
    written_ = true;
    return true;
}

bool restore_save_backup(const fs::path& save, std::string& error) {
    const fs::path backup = save_backup_path(save);
    std::vector<uint8_t> old, current;
    if (!read_file(backup, old)) {
        error = "cannot read " + utf8_string(backup);
        return false;
    }
    if (!holds_game(old)) {
        error = "no game saved in " + utf8_string(backup);
        return false;
    }
    std::error_code old_ec, current_ec, ec;
    const fs::file_time_type old_time = fs::last_write_time(backup, old_ec);
    const fs::file_time_type current_time = fs::last_write_time(save, current_ec);
    if (!read_file(save, current) && fs::exists(save, ec)) {  // it would be lost
        error = "cannot read " + utf8_string(save);
        return false;
    }
    if (!write_file_safely(save, old.data(), old.size(), true, error)) return false;
    if (!old_ec) fs::last_write_time(save, old_time, ec);
    if (!holds_game(current)) return true;
    std::string kept;
    if (!write_file_safely(backup, current.data(), current.size(), true, kept)) {
        // The restored save is in place, but the one it replaced is gone from the disk: put it back.
        std::string undo;
        if (write_file_safely(save, current.data(), current.size(), true, undo)) {
            if (!current_ec) fs::last_write_time(save, current_time, ec);
            error = kept;
            return false;
        }
        NTR_LOG("[save] the replaced save was not kept: %s\n", kept.c_str());
        return true;
    }
    if (!current_ec) fs::last_write_time(backup, current_time, ec);
    return true;
}

}  // namespace ntr
