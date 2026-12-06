# claude-harness

Harness Claude Code tingkat user: dipasang sekali di `~/.claude`, berlaku di **semua project**.
Tujuannya hemat token tanpa menurunkan kualitas, dengan guardrail yang dijalankan mesin, dan
mendukung pola **parent session + beberapa worker session** yang bisa kamu lihat satu per satu.

## Isi

| Bagian | File | Jenis | Fungsi |
|---|---|---|---|
| Aturan global | `global/CLAUDE.md` | instruksi | disiplin token, cara kerja, default stack (Go, Swift, Flutter, SvelteKit, Tauri) |
| Permissions | `settings/harness.settings.json` | dipaksakan | izinkan perintah aman, minta konfirmasi untuk push/reset, larang baca secret |
| Hook format | `hooks/format.py` | dipaksakan | format otomatis setelah edit (goimports/gofmt, swiftformat, dart format, rustfmt, prettier lokal) |
| Hook guard | `hooks/guard.py` | dipaksakan | blokir `rm -rf ~`, force-push ke main, baca `.env`; minta izin untuk reset --hard dan menambah dependency |
| Hook session start | `hooks/session_start.py` | konteks | 1 baris info: branch, ada handoff atau tidak, status worker |
| Statusline | `statusline/statusline.py` | visibilitas | model, folder, branch, **ctx %** berwarna, biaya sesi |
| Subagent | `agents/explorer.md` (Haiku), `agents/reviewer.md` (Sonnet) | delegasi | pencarian murah dan review diff tanpa memenuhi konteks utama |
| Commands | `commands/*.md` | alur kerja | lihat tabel di bawah |
| Skill | `skills/session-orchestration/` | pengetahuan on-demand | protokol parent/worker + template brief dan status |
| Script | `bin/hs-spawn` | otomasi | bikin worktree + buka sesi worker (tmux / Terminal / iTerm) |

### Commands

| Command | Kapan dipakai |
|---|---|
| `/setup-project` | sekali per project: bikin CLAUDE.md project, entri `.gitignore`, permission project |
| `/handoff` → `/clear` → `/pickup` | pindah ke konteks bersih tanpa kehilangan progres (cara hemat paling ampuh) |
| `/check [base]` | review diff lewat subagent reviewer |
| `/orchestrate <tugas>` | (parent) pecah tugas besar jadi 2–4 worker paralel |
| `/worker <brief>` | (worker) dijalankan otomatis oleh `hs-spawn` |
| `/board` · `/board answer T2 <pesan>` | (parent) lihat progres dari file status; jawab pertanyaan worker |
| `/integrate` | (parent) merge branch worker sesuai urutan dependency, verifikasi, bersih-bersih |

Nama command sengaja tidak memakai nama built-in (`/review`, `/resume`, `/status`, `/init`) supaya nggak bentrok.

## Instalasi

```bash
git clone <repo-kamu>/claude-harness ~/claude-harness   # atau ekstrak zip ke ~/claude-harness
cd ~/claude-harness && ./install.sh
echo 'export PATH="$HOME/claude-harness/bin:$PATH"' >> ~/.zshrc   # untuk hs-spawn
```

Apa yang dilakukan installer (aman dijalankan ulang):
- symlink `~/.claude/harness` → repo ini, lalu symlink commands, agents, dan skills ke `~/.claude/…` (file milikmu dengan nama sama **tidak ditimpa**)
- menambahkan satu baris `@~/.claude/harness/global/CLAUDE.md` di awal `~/.claude/CLAUDE.md` (isi lamamu tetap ada)
- **merge** permissions, hooks, dan statusline ke `~/.claude/settings.json` (backup otomatis `settings.json.bak-*`; statusline lama milikmu tidak diganti)

Update cukup dengan `git pull`, karena semuanya symlink. Hapus dengan `./uninstall.sh`, yang hanya menghapus yang ditambahkan harness.

Butuh: `python3` (sudah ada kalau Xcode Command Line Tools terpasang), `git`. Opsional: `tmux`, formatter masing-masing stack.

## Alur harian (single session)

1. Buka project → statusline menunjukkan ctx %. Kalau project belum punya CLAUDE.md, jalankan `/setup-project`.
2. Kerja seperti biasa. Format dan guard jalan otomatis.
3. ctx kuning/merah atau ganti topik → `/handoff`, `/clear`, `/pickup`.
4. Sebelum commit → `/check`.

## Alur parent + worker

```
terminal 1 (parent, main worktree)        terminal 2..n (worker, worktree sendiri)
/orchestrate "fitur X: API Go + app Flutter + web"
  → kontrak + tabel tugas → kamu OK
  → tulis brief, jalankan hs-spawn T1..T3  ─────▶  claude "/worker …/tasks/T1.md"
/board  ◀── baca status/T*.md (≤20 baris)  ◀─────  update status di tiap checkpoint
/board answer T2 "pakai endpoint v2"  ─────────▶  baca inbox/T2.md di checkpoint berikutnya
/integrate  → merge hs/T1..T3, verifikasi, tanya sebelum hapus worktree
```

Prinsipnya: **kamu** yang melihat semua sesi; **parent** hanya membaca file status pendek. Dengan begitu
konteks setiap sesi tetap kecil, dan itu yang membuatnya murah sekaligus tajam.
Pakai hanya untuk 2–4 stream yang independen dan cukup besar, karena biaya naik sebanding jumlah sesi.

Kalau worktree baru butuh setup (misalnya `flutter pub get`, `npm ci`, `go mod download`), buat
`.claude/worktree-setup.sh` (executable) di project. `hs-spawn` akan menjalankannya otomatis.

## Kustomisasi

- Aturan global: edit `global/CLAUDE.md`. Jaga tetap pendek, karena file ini dibaca setiap sesi.
- Matikan format otomatis: per project `touch .claude/no-format`; global `export HARNESS_FORMAT=0`.
- Tambah aturan guard: edit daftar `BLOCK` / `ASK` di `hooks/guard.py`.
- Per project, CLAUDE.md dan `.claude/settings.json` milik project selalu mengalahkan harness.
- File yang dibaca model (CLAUDE.md, commands, agents, skill) ditulis dalam bahasa Inggris supaya ringkas; Claude tetap membalas dalam Bahasa Indonesia.
