# dakshcore.github.io

Portfolio site for Daksh Chaudhary. Next.js (App Router, static export), TypeScript, Tailwind v4, Motion.

## Run it

```bash
npm install
npm run dev      # http://localhost:3000
npm run build    # static site in out/
npm run lint
```

## Fill in your material

All page text lives in `lib/content.ts`. Any value set to `null` shows on the page as a dashed `[FILL]` box until you replace it.

Figures, dates and the three research projects come from `Daksh_Chaudhary_Resume_Finance_v9.docx`. `public/resume.pdf` is a Word export of that file. If you edit the resume, export a new PDF over `public/resume.pdf` and update the matching figures in `lib/content.ts` so the site and resume agree.

Still to supply:

| Slot | Where to put the file | What to change in `lib/content.ts` |
| --- | --- | --- |
| Portrait photo, 4:5, at least 1200x1500 | `public/media/portrait.jpg` | `about.portrait = "/media/portrait.jpg"` |
| Titan DCF workbook | `public/files/titan-dcf.xlsx` | `titan.modelFile = "/files/titan-dcf.xlsx"` |
| Titan output-sheet screenshot, 16:10, at least 1600x1000 | `public/media/titan-dcf.png` | `titan.screenshot = "/media/titan-dcf.png"` |
| Iron Path screenshot, 16:10, at least 1600x1000 | `public/media/iron-path.png` | `projects.ironPath.image = "/media/iron-path.png"` |
| Iron Path live app URL | none | `projects.ironPath.links[0].href` |
| Iron Path code URL | none | `projects.ironPath.links[1].href` |
| NAKSH design sample, 4:3, at least 1200x900 | `public/media/naksh.jpg` | `projects.naksh.image = "/media/naksh.jpg"` |
| NAKSH society page (or delete the line) | none | `projects.naksh.links[0].href` |
| Clipping automation code URL | none | `projects.clipping.links[0].href` |

Before you publish, search the built page for `[FILL]` to make sure none are left.

The Tools grid in `components/Toolkit.tsx` lists Excel, Python, pandas, NumPy, SciPy, Claude, React, Git and GitHub. That is the resume's Tools line plus React (Iron Path) and GitHub.

The "Try the DCF" widget in the hero uses illustrative inputs (base cash flow set to 100). It shows how a DCF works and does not claim to be Titan's numbers.

## Deploy to GitHub Pages

`dakshcore.github.io` is a user site, so it is served from the domain root and needs no `basePath`.

1. Push this project to the `main` branch of the `Dakshcore/Dakshcore.github.io` repository. This replaces the current site.
2. In the repository, open Settings, then Pages, and set Source to "GitHub Actions".
3. `.github/workflows/deploy.yml` builds with `npm ci` and `npm run build` on every push to `main`, then publishes `out/`.

The old site used the anchors `#valuer`, `#comps` and `#options`. They will no longer exist. `#titan` still works.

## Design notes

- Dials: design variance 7, motion 6, density 4.
- One neutral family (cool zinc) and one accent (amber). Dark by default, follows the OS setting until the visitor uses the toggle, then remembers the choice.
- Geist and Geist Mono through `next/font`. Square corners everywhere.
- Icons are Phosphor. Tool logos come from `simple-icons`, except Excel, which simple-icons does not carry, so it uses Phosphor's Excel icon.
- Motion respects the visitor's reduced-motion setting (`components/MotionProvider.tsx`).
- Colors are CSS variables in `app/globals.css`. All text and accent pairs pass WCAG AA in both themes.
