# Davin Williem's portfolio

Live at https://davin-williem-portfolio.vercel.app

A single static page built with [Astro](https://astro.build) and Tailwind CSS. Charts and diagrams are plain HTML and CSS.

## Edit the content

All text, numbers and links are in `src/content.ts`.

The "Download CV" link serves `public/davin-williem-cv.pdf`. Replace that file to update the CV, or set `cvUrl` to `null` to hide the link. Everything in `public/` is visible to anyone, so check the PDF for private details such as a phone number first.

`public/og.png` is the image shown when the site is shared. It is a static file, so replace it if the headline changes.

## Commands

```sh
npm install
npm run dev      # local site at http://localhost:4321
npm run check    # type check
npm run build    # production build in dist/
```

Pushing to `main` deploys the site on Vercel.
