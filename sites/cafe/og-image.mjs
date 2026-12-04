// Regenerate public/og.png: `node og-image.mjs` (uses sharp, bundled with Astro).
import sharp from 'sharp';
const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630">
<defs><radialGradient id="s" cx="50%" cy="45%" r="60%"><stop offset="0" stop-color="#f29a63"/><stop offset=".55" stop-color="#d4592a"/><stop offset="1" stop-color="#8f3215"/></radialGradient></defs>
<rect width="1200" height="630" fill="#2b1d16"/>
<rect x="800" y="60" width="320" height="510" rx="160" fill="url(#s)"/>
<g transform="translate(860 230)"><path d="M0 60h200v60a100 80 0 0 1-200 0z" fill="#f6efe4"/><path d="M200 75h16a32 32 0 0 1 0 64h-26" fill="none" stroke="#f6efe4" stroke-width="14"/><ellipse cx="100" cy="60" rx="100" ry="16" fill="#4a3226"/>
<g fill="none" stroke="#f6efe4" stroke-width="7" stroke-linecap="round"><path d="M70 -40c-20 22 20 34 0 66"/><path d="M100 -60c-24 26 24 40 0 76"/><path d="M130 -40c-20 22 20 34 0 66"/></g></g>
<text x="80" y="180" font-family="Segoe UI, Arial, sans-serif" font-size="26" letter-spacing="6" fill="#e0703f" font-weight="600">NEIGHBOURHOOD COFFEE HOUSE</text>
<text x="80" y="310" font-family="Georgia, serif" font-size="110" fill="#f6efe4" font-weight="700">Ember <tspan font-style="italic" fill="#e0703f">&amp;</tspan> Oat</text>
<text x="80" y="400" font-family="Georgia, serif" font-size="44" font-style="italic" fill="#d9c7a8">Slow coffee, warm mornings.</text>
<text x="80" y="540" font-family="Segoe UI, Arial, sans-serif" font-size="24" fill="#d9c7a8">Fictional demo · coffee · pastries · brunch</text>
</svg>`;
await sharp(Buffer.from(svg)).png({ compressionLevel: 9 }).toFile('public/og.png');
console.log('wrote public/og.png');
