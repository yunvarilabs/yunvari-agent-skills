# Kurulum rehberi

[English](../en/installation.md)

Bütün komutların Windows için `AD.ps1`, Linux ve macOS için `AD.sh` hâli vardır; seçenekleri aynıdır.

## Dosyalar nereye gider?

| Araç | `--agent` | Kullanıcı düzeyi | Proje düzeyi |
|---|---|---|---|
| Claude Code | `claude-code` | `~/.claude/skills` | `.claude/skills` |
| Codex, Antigravity, Copilot, Gemini CLI, OpenCode, Windsurf / Devin Desktop, Roo Code | `codex`, `antigravity`, `copilot`, `gemini-cli`, `opencode`, `windsurf`, `roo-code` | `~/.agents/skills` | `.agents/skills` |
| Cursor | `cursor` | doğrulanamadı, reddedilir | `.cursor/skills` |

`~` kullanıcı klasörün demektir. Antigravity'nin kendi klasörü de vardır; aynı skill iki kez kurulmasın diye ortak klasör kullanılır.

## Seçenekler

| Seçenek | Anlamı |
|---|---|
| `--agent a,b` / `all` | araçlar veya bilgisayarda bulunan hepsi |
| `--package a,b` / `all` | `common`, `video`, `mobile`, `web` |
| `--skill a,b` | tek tek skill |
| `--project KLASÖR` | yalnız bir projeye kur |
| `--dry-run` | planı göster, hiçbir şeyi değiştirme |
| `--yes` | sorma |
| `--force` | çakışan veya değiştirilmiş skill'i yedekleyip değiştir |
| `--link` | kopyalamak yerine bu klasöre bağla |

## Planın dili

`add` eklenecek, `update` güncellenecek, `same` aynı. `keep`: sen değiştirmişsin, yeni sürüm yok. `CONFLICT`: aynı adlı başka bir skill var ya da hem sen değiştirmişsin hem yeni sürüm çıkmış; dokunulmaz.

## Güvenlik

- Her skill kopyadan önce ve sonra doğrulanır.
- Değişen veya silinen her şey önce `~/.yunvari-agent-skills/backups` klasörüne taşınır. Bir adım bozulursa hepsi geri alınır.
- `rollback` son değişikliği geri alır.
- Araçların ayar dosyalarına dokunulmaz.

## Video skill'leri için ek paketler

```
./yas.ps1 deps                       # kurulu skill'ler için ne eksik?
./yas.ps1 deps --package mobile,web  # yalnız bu paketler için; --skill AD da olur
./yas.ps1 deps --install             # ayrı bir Python ortamına kurar
./yas.ps1 deps --install --whisper   # konuşma çözümleme dahil
```
Kendi Python kurulumun değişmez. FFmpeg, Node.js ve Git için gereken komut ekranda gösterilir.

## Sorunlar

| İleti | Çözüm |
|---|---|
| Python 3.9 or newer is required | Python kur, yeni terminal aç |
| betik çalıştırma kapalı | `powershell -ExecutionPolicy Bypass -File install.ps1` |
| files do not match skills-lock.json | indirme eksik veya dosya değişmiş; yeniden klonla |
| araç skill'i göstermiyor | aracı yeniden başlat, `status` komutuna bak |
