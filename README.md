# pragmatist

Plugin Claude Code untuk kerja yang hemat token tanpa menurunkan kualitas: aturan kerja ringkas,
guardrail yang dijalankan mesin, `handoff`/`pickup`, subagent murah untuk pencarian dan review, serta pola
**parent session + beberapa worker session** di git worktree.

Repo ini sekaligus **marketplace** dan **plugin**, jadi cukup bagikan link GitHub-nya.

## Instalasi

Memasang pragmatist juga memasang perfectionist (dokumentasi fitur yang hidup). Lihat
https://github.com/mukhtarfauzi/perfectionist.

Di project yang memakai perfectionist, guard menolak `brainstorming`, `writing-plans`, `executing-plans`
dan `subagent-driven-development` yang dipanggil model dan mengarahkan ke `perfectionist-think`,
`perfectionist-plan` dan `perfectionist-build`. Skill yang Anda ketik sendiri tetap jalan.

### Untuk satu project (disarankan)

Jalankan di folder project:

```bash
claude plugin marketplace add mukhtarfauzi/pragmatist --scope project
```

```bash
claude plugin install pragmatist@pragmatist --scope project
```

Ini menulis `extraKnownMarketplaces` dan `enabledPlugins` ke `.claude/settings.json` milik project.
**Commit file itu.** Setiap orang lain yang meng-clone project cukup menjalankan perintah `install` di atas
sekali saja. Plugin hanya aktif setelah folder project dipercaya (trust) di Claude Code.

### Untuk semua project di komputermu

```bash
claude plugin marketplace add mukhtarfauzi/pragmatist
```

```bash
claude plugin install pragmatist@pragmatist
```

### Dari dalam sesi Claude Code

```
/plugin marketplace add mukhtarfauzi/pragmatist
/plugin install pragmatist@pragmatist
```

Panel install akan menanyakan scope: `user` (semua project), `project` (dibagikan lewat git), atau
`local` (project ini, hanya untukmu).

### Coba tanpa install

```bash
claude --plugin-dir /path/ke/pragmatist
```

Butuh `python3` dan `git`. Opsional: `tmux` dan formatter masing-masing stack.

## Isi

| Bagian | File | Fungsi |
|---|---|---|
| Aturan kerja | `rules/core.md` | disuntikkan saat sesi mulai: disiplin token, cara kerja, default stack (Go, Swift, Flutter, SvelteKit, Tauri) |
| Hook session start | `hooks/session_start.py` | aturan di atas + 1 baris info: branch, ada handoff atau tidak, status worker |
| Hook guard | `hooks/guard.py` | blokir `rm -rf ~`, force-push ke main, baca `.env`/keystore; minta izin untuk reset --hard, force-push, dan menambah dependency |
| Hook format | `hooks/format.py` | format otomatis setelah edit (goimports/gofmt, swiftformat, dart format, rustfmt, prettier lokal) |
| Subagent | `agents/explorer.md` (Haiku), `agents/reviewer.md` (Sonnet) | pencarian murah dan review diff tanpa memenuhi konteks utama |
| Commands | `commands/*.md` | lihat tabel di bawah |
| Skill | `skills/session-orchestration/` | protokol parent/worker + template brief dan status |
| Script | `bin/hs-spawn` | bikin worktree + buka sesi worker (tmux / Terminal / iTerm); otomatis ada di PATH tool Bash selama plugin aktif |
| Statusline | `statusline/statusline.py` | model, folder, branch, ctx % berwarna, biaya sesi (dipasang lewat `/pragmatist:statusline`) |

### Commands

Semua command plugin memakai awalan `pragmatist:`.

| Command | Kapan dipakai |
|---|---|
| `/pragmatist:setup-project` | sekali per project: CLAUDE.md project, entri `.gitignore`, permission project |
| `/pragmatist:handoff` → `/clear` → `/pragmatist:pickup` | pindah ke konteks bersih tanpa kehilangan progres (cara hemat paling ampuh) |
| `/pragmatist:check [base]` | review diff lewat subagent reviewer |
| `/pragmatist:orchestrate <tugas>` | (parent) pecah tugas besar jadi 2–4 worker paralel |
| `/pragmatist:worker <brief>` | (worker) dijalankan otomatis oleh `hs-spawn` |
| `/pragmatist:board` · `/pragmatist:board answer T2 <pesan>` | (parent) lihat progres dari file status; jawab pertanyaan worker |
| `/pragmatist:integrate` | (parent) merge branch worker sesuai urutan dependency, verifikasi, bersih-bersih |
| `/pragmatist:statusline` | sekali per komputer: pasang statusline ke `~/.claude/settings.json` |

## Yang tidak bisa dibawa plugin

Plugin Claude Code tidak bisa memasang permission rules, `statusLine`, atau CLAUDE.md global. Penggantinya:

- **CLAUDE.md global** → `rules/core.md` disuntikkan oleh hook SessionStart (dilewati saat `resume`).
- **Deny rules** (baca secret, force-push) → ditangani hook `guard.py`.
- **Allow rules** (perintah aman tanpa prompt) → `/pragmatist:setup-project` menuliskannya ke `.claude/settings.json` project.
- **Statusline** → `/pragmatist:statusline` menyalin script ke `~/.claude/` dan mengatur `statusLine`. Statusline hanya tampil di CLI terminal.

## Alur harian (single session)

1. Buka project. Kalau project belum punya CLAUDE.md, jalankan `/pragmatist:setup-project`.
2. Kerja seperti biasa. Format dan guard jalan otomatis.
3. Konteks sudah penuh atau ganti topik → `/pragmatist:handoff`, `/clear`, `/pragmatist:pickup`.
4. Sebelum commit → `/pragmatist:check`.

## Alur parent + worker

```
terminal 1 (parent, main worktree)        terminal 2..n (worker, worktree sendiri)
/pragmatist:orchestrate "fitur X: API Go + app Flutter + web"
  → kontrak + tabel tugas → kamu OK
  → tulis brief, jalankan hs-spawn T1..T3  ─────▶  claude "/pragmatist:worker …/tasks/T1.md"
/pragmatist:board  ◀── baca status/T*.md      ◀─────  update status di tiap checkpoint
/pragmatist:board answer T2 "pakai endpoint v2" ──▶  baca inbox/T2.md di checkpoint berikutnya
/pragmatist:integrate → merge hs/T1..T3, verifikasi, tanya sebelum hapus worktree
```

Prinsipnya: **kamu** yang melihat semua sesi; **parent** hanya membaca file status pendek. Dengan begitu
konteks setiap sesi tetap kecil, dan itu yang membuatnya murah sekaligus tajam.
Pakai hanya untuk 2–4 stream yang independen dan cukup besar, karena biaya naik sebanding jumlah sesi.

Worker berjalan di worktree baru, jadi plugin harus aktif di sana juga: install dengan scope `user`, atau
commit `.claude/settings.json` (scope `project`) sebelum menjalankan `hs-spawn`.

Kalau worktree baru butuh setup (misalnya `flutter pub get`, `npm ci`, `go mod download`), buat
`.claude/worktree-setup.sh` (executable) di project. `hs-spawn` akan menjalankannya otomatis.

## Kustomisasi

- Matikan aturan yang disuntikkan: `export PRAGMATIST_RULES=0` (`HARNESS_RULES=0` tetap berlaku).
- Matikan format otomatis: per project `touch .claude/no-format`; global `export PRAGMATIST_FORMAT=0` (`HARNESS_FORMAT=0` tetap berlaku).
- Per project, CLAUDE.md dan `.claude/settings.json` milik project selalu mengalahkan pragmatist.
- File yang dibaca model (aturan, commands, agents, skill) ditulis dalam bahasa Inggris supaya ringkas;
  Claude tetap membalas dalam bahasa penggunanya.

## Pindah dari `harness`

Sampai versi 2.x plugin ini bernama `harness` (marketplace `claude-harness`). Pemasangan lama tidak
ikut berganti nama. Lepas yang lama, lalu pasang dengan nama baru:

```bash
claude plugin uninstall harness@claude-harness
claude plugin marketplace remove claude-harness
```

Command berganti awalan dari `/harness:` menjadi `/pragmatist:`. Kalau sebelumnya memasang statusline,
jalankan `/pragmatist:statusline` sekali lagi.

## Mengembangkan dan merilis

- Uji lokal: `claude --plugin-dir .`, lalu `/reload-plugins` setelah mengedit.
- Validasi: `claude plugin validate .`
- Rilis: naikkan `version` di `.claude-plugin/plugin.json`, lalu push. Pengguna yang sudah memasang memperbarui
  dengan `claude plugin marketplace update pragmatist`. Tanpa menaikkan versi, mereka tetap memakai salinan lama.

## Lisensi

MIT, lihat [LICENSE](LICENSE).
