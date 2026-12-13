# CLAUDE.md — Whyforia ep. 004 (Why Gen Z isn't having kids)

Regulile generale, vocea, uneltele și istoricul: `whyforia/whyforia-core`, `CLAUDE.md` (sursa de adevăr). Aici: deciziile episodului.

## 0. Episodul
| | |
|---|---|
| Subiect (ales de proprietar, 10 dec 2026, 12:45) | **De ce Generația Z nu face copii** — seria „Gen Z, Explained” după ep. 002 (dating) și ep. 003 (primul job) |
| Cerința proprietarului | frica de viitor, **inclusiv incertitudinea legată de AI**, ca motiv al Gen Z (și nu numai) |
| Mod de lucru (proprietarul, 12:45) | se lucrează continuu, dar **cu aprobarea lui după fiecare etapă** |
| Research de subiect | `research/ep004-topic.md` (citirea 1; citirea 2 a vitezei programată 16:45) |
| Fapte și surse | `research/ep004-facts.md` (S1–S12, prima trecere 10 dec 2026) |
| Titlu (aprobat de proprietar, 12:58) | **Why Gen Z Isn't Having Kids (It's Not Selfishness)** |
| Script | `episodes/004-gen-z-kids.md` (v3: draft → fapte + lungime → retenție + regulile canalului) ← `sound/ep004/ep004_lines.json` |
| Plan vizual | `plans/ep004-visual.md` (camera mică, prânzul de duminică, lista de bifat, șervețelul; 8 scene-cheie) |
| Thumbnail | **T3 „MAYBE NEVER?”** (ales de proprietar, 10 dec 2026, 12:55): camera de copil goală, Dan și Maya; **Maya fără nimic pe cap, părul vizibil** (coadă castanie, `hair_style="pony"`) — regulă pentru personajele feminine |
| Personaje | Dan și Maya din ep. 002 (kit02) |

## Jurnal
| Data | Ce |
|---|---|
| 2026-12-10 | Repo pornit (era gol); kit02/kit27/engine din `whyforia-core`; research de subiect copiat; fișa de fapte (CDC 2025, Pew 2024/2025, UNFPA 2025 și 2026, LendingTree 2026, Ivanova & Balbo 2024, Gallup Gen Z AI 2026, Pew AI 2025); 4 schițe de thumbnail. **Etapa 1 trimisă proprietarului spre aprobare** |
| 2026-12-10 | **Thumbnail ales: T3 „MAYBE NEVER?”** (12:55); Maya refăcută cu părul vizibil (coadă castanie), fără nimic pe cap |
| 2026-12-10 | Titlul aprobat (12:58). Regulile din videoul YouTube Insider („variety content”) adoptate pentru toate episoadele (13:02, `whyforia-core`): ancoră, format de show, personaje fixe Dan și Maya, formula de script, testul „100 de canale”, un experiment pe episod. Descrierea canalului actualizată cu fraza-misiune. Script v3 (95 de replici, ~1.300 de cuvinte) + plan vizual; LanguageTool en-GB: 2 corecturi reale (a8/a9, b8b), restul alarme false. **Etapa 2 trimisă proprietarului spre aprobare** |
| 2026-12-10 | **Etapa 2 aprobată** (13:11): scriptul v3 și planul vizual. Pornită vocea: `tts-parallel.yml` → `voice-tests:lines/ep004-v1/` (95 de replici, Whyforia Narrator v1, CPU) |
| 2026-12-10 | Vocea: 100 de replici (`voice-tests:lines/ep004-v1`), QA pe două modele ASR; refăcute a1, c3, g1, h5, g7 (coadă tăiată / început slab), b11 (reformulată), f9b („a loan” auzit „alone” → „a mortgage”), e5c („three in four” → „three out of four”). Mix v1 = 7:37, sub pragul de 8 min → +5 replici cu surse (b3b, c3c, e5c, f6b, g8b) și pauza de bază 0,7 s: **mix v2 = 8:14, −14,0 LUFS, vârf −1,4 dBFS** (`renders:audio/ep004_audio.*`). Lecție: nu ascunde erorile de `git push` (un push respins a făcut un run TTS pe JSON-ul vechi). **Etapa 3 trimisă proprietarului spre aprobare** |
| 2026-12-10 | ASR pe mixul final (`reports/voice_qa_3.json`, două modele): muzica nu acoperă nicio replică; diferențele rămase sunt doar cifre scrise altfel („twenties” → „20s”, „zero point seven two”) și „Gen Zee” → „Gen Z”. Mixul v2 e curat |
| 2026-12-10 | **Etapa 4 (grafica) pornită** după aprobarea etapei 3 (14:25): `scenes_ep004.py` (155 de cadre, 7 capitole, toate ≤ 4,92 s, 0 reframe-uri), `ep004.py` (montaj din ep003; tăietura cade pe cuvânt/împărțire egală când alinierea nu are cuvinte, ex. b3b), plan vizual respectat (camera mică = prima imagine = T3, prânzul de duminică, lista de bifat, șervețelul, cei doi drumeți, Dan noaptea cu ochiul AI, lumina aprinsă și ușa deschisă). `audit_frames.py`: 0 erori; foi de contact verificate (etichetele graficelor trecute pe cerneală închisă, LATER ne-oglindit, prețul din d2 în cadru). Randare 1080p pornită (`render-episode.yml`, run 1) |
| 2026-12-10 | **Randare 1080p: Release `ep004-render-1`** (`whyforia_ep004_scale1.mp4` 172 MB + `whyforia_ep004_preview_720p.mp4` 25 MB, 8:13,6), toate cele 18 părți reușite. Verificat pe 720p: durata = mixul, cadrele cad pe replicile lor (b10 la 2:00, f5 la 5:30, h8 la final). **Etapa 4 trimisă proprietarului spre aprobare** |
| 2026-12-10 | **Etapa 4 aprobată** (proprietarul, 16:40), cu o observație: scena d1 (3:05, agentul imobiliar mult mai mare decât Dan și Maya) nu se mai modifică acum, dar regula „fără oameni giganți lângă alți oameni” e notată pentru toate episoadele (`whyforia-core`, PIPELINE 6b.13). `audit_frames.py` are acum verificarea „SCALE”; pe ep. 004 semnalează d1 și f11, lăsate așa la cererea proprietarului |
| 2026-12-10 | **Corectura scenelor cu oameni de mărimi diferite (proprietarul, 16:44: „refă scenele cu probleme”):** d1 (agentul imobiliar, Dan și Maya acum la aceeași mărime și pe aceeași linie a solului) și f11 (Dan pe scaun, la aceeași scară ca Maya în ușă). `audit_frames.py`: 0 semnalări. Randare 1080p nouă pornită (`ep004-render-2`) |
| 2026-12-10 | **Randare 1080p: Release `ep004-render-2`** (8:13,6), cu d1 și f11 corectate; verificat pe 720p la 3:06 și 6:17: oamenii au aceeași mărime. Trimisă proprietarului; 4K așteaptă acordul lui |
| 2026-12-10 | **Publicarea ep. 004: săptămâna viitoare** (proprietarul, 17:58). Ziua exactă și 4K-ul rămân de stabilit cu el |
| 2026-12-10 | **Pachetul de upload pregătit** (proprietarul, 17:59: „pregătește tot”): `episodes/publish/004-youtube.md` (descriere, 8 capitole, surse S1–S12, tag-uri, setări; variantă scurtă de titlu „Gen Z Isn't Having Kids. Here's Why.” pentru un eventual test de titlu), subtitrare EN `004-captions-en.srt` (188 de replici, cifre scrise, replici lungi împărțite la virgulă; `scripts/make_captions_ep004.py`), **14 limbi** în `captions004/` (ro, es, pt-BR, de, fr, it, pl, tr, ru, id, vi, hi, ja, ko; `scripts/build_captions_ep004.py`: 0 erori, doar avertismente de viteză de citire și cifre scrise ca numerale în ja/ko), titluri + descrieri traduse în `004-translations.json` / `004-translations-built.json`, thumbnail-uri finale `thumbnails/final/` (T3 + T4 pentru testul A/B). **4K pornit** (`render-episode.yml`, scale=2, run 3) |
| 2026-12-10 | **Ep. 004 rămâne pe GitHub** (proprietarul, 18:13): nu se urcă acum; upload-ul (unlisted/public) se face săptămâna viitoare, împreună cu proprietarul |
| 2026-12-10 | **4K gata: Release `ep004-render-3`** (`whyforia_ep004_scale2.mp4`, 573 MB, + 720p). Rămâne pe GitHub până la upload-ul de săptămâna viitoare |
| 2026-12-13 | **Corecturi (proprietarul, 09:37):** o farfurie în fața fiecărui personaj (a1, a3, a3b, h1); Dan și Maya stau deja la masă când vine mama cu mâncarea (a1b); toți trei la masă când mama întreabă (a3b); scena „Do you believe the world your child grows up in…” (e1): un copil în pat, cu picioarele sub pătură, privind fericit pe geam. 4K: Release `ep004-render-6` (folosește-l pe acesta la upload) |
