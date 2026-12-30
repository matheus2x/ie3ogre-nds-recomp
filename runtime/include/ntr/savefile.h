// The .sav file on disk: writes that never leave a damaged save in place of a good one, and
// "<save>.bak" (saves/x.sav.bak), the save as it was before the last session that wrote it.
// Shared by the game (arm7_card.cpp writes) and the launcher (saves.cpp restores).
#pragma once

#include <cstddef>
#include <cstdint>
#include <filesystem>
#include <string>
#include <vector>

namespace ntr {

// Writes `path` through "<path>.tmp" and a rename, only after the write and the close worked.
// On failure `path` keeps what it had, the temporary file is removed and `error` says why.
// `sync` also waits for the data to reach the disk before the rename (slower).
bool write_file_safely(const std::filesystem::path& path, const uint8_t* data, size_t size, bool sync, std::string& error);

std::filesystem::path save_backup_path(const std::filesystem::path& save);

// The save of one game session.
class SaveFile {
public:
    // Reads the save; false when there is none (a new game) or it cannot be read.
    bool open(const std::filesystem::path& path);
    // The file as open() found it: what the backup will hold.
    const std::vector<uint8_t>& original() const { return original_; }
    // Replaces the save. Before the first write of the session, the original becomes the backup
    // if there is a game in it, so a damaged save never takes the place of a good backup. A
    // backup that fails is logged and tried again at the next write; the save is written anyway.
    bool write(const uint8_t* data, size_t size, std::string& error);

private:
    void back_up();

    std::filesystem::path path_;
    std::vector<uint8_t> original_;
    std::filesystem::file_time_type original_time_{};
    bool has_time_ = false;
    bool written_ = false;
    bool backup_pending_ = true;
    bool backup_error_logged_ = false;
};

// Puts the backup in place of the save. The save that was there becomes the backup, so restoring
// again undoes it; one without a game in it (damaged) is dropped and the backup stays.
// Not while the game runs: it would write its own copy over it.
bool restore_save_backup(const std::filesystem::path& save, std::string& error);

}  // namespace ntr
