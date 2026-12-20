// Capture les écrans de l'app Bakko (mode démo, données fictives) en 1170 × 2532 (390 × 844 à ×3).
// Écrans fixes en PNG dans ../assets/screens, séquences animées (pluie de pièces, gain) en frames JPEG
// horodatées dans ../.tmp-tts/seq/<nom>, puis montées en MP4 par montage.py.
//   node capture.mjs            (le serveur de l'app doit tourner sur http://localhost:5180)
import fs from 'node:fs'
import path from 'node:path'
import { createRequire } from 'node:module'

const require = createRequire('C:/Users/DG/AppData/Roaming/npm/node_modules/@playwright/cli/package.json')
const { chromium } = require('playwright-core')

const HERE = path.dirname(new URL(import.meta.url).pathname).replace(/^\/([A-Z]:)/, '$1')
const OUT = path.join(HERE, '..', 'assets', 'screens')
const SEQ = path.join(HERE, '..', '.tmp-tts', 'seq')
const APP = 'http://localhost:5180'
fs.mkdirSync(OUT, { recursive: true })
fs.mkdirSync(SEQ, { recursive: true })

const browser = await chromium.launch({
  executablePath: 'C:/Users/DG/.cache/hyperframes/chrome/chrome-headless-shell/win64-158.0.8127.107/chrome-headless-shell-win64/chrome-headless-shell.exe',
})
const ctx = await browser.newContext({
  viewport: { width: 390, height: 844 },
  deviceScaleFactor: 3,
  isMobile: true,
  hasTouch: true,
  locale: 'fr-FR',
  timezoneId: 'Africa/Lome',
  serviceWorkers: 'block',
})
await ctx.addInitScript(() => {
  localStorage.setItem('bakko-mode', 'demo')
  const off = new Date('2026-12-17T19:24:00Z').getTime() - Date.now()
  const RD = Date
  class FD extends RD {
    constructor(...a) { if (a.length === 0) super(RD.now() + off); else super(...a) }
    static now() { return RD.now() + off }
  }
  window.Date = FD
})
const page = await ctx.newPage()
const wait = (ms) => page.waitForTimeout(ms)

async function shot(name, opts = {}) {
  await page.evaluate(() => document.fonts.ready)
  await page.screenshot({ path: path.join(OUT, name + '.png'), ...opts })
  console.log('écran', name)
}

// Séquence animée en temps réel : capture continue de Chrome (60 images/s, 390 × 844), avec l'heure de chaque image.
// Le clic part au temps t0. (Le pas à pas en temps virtuel bloque Chrome pendant la pluie de pièces.)
async function record(name, label, secs) {
  const dir = path.join(SEQ, name)
  fs.rmSync(dir, { recursive: true, force: true })
  fs.mkdirSync(dir, { recursive: true })
  const cdp = await ctx.newCDPSession(page)
  const frames = []
  cdp.on('Page.screencastFrame', async (f) => {
    const n = String(frames.length).padStart(4, '0')
    fs.writeFileSync(path.join(dir, n + '.jpg'), Buffer.from(f.data, 'base64'))
    frames.push({ file: n + '.jpg', t: f.metadata.timestamp })
    await cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {})
  })
  await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 95, everyNthFrame: 1 })
  await wait(300)
  const t0 = Date.now() / 1000
  await btn(label).click()
  await wait(secs * 1000)
  await cdp.send('Page.stopScreencast')
  await cdp.detach()
  fs.writeFileSync(path.join(dir, 'frames.json'), JSON.stringify({ t0, frames }, null, 1))
  console.log('séquence', name, frames.length, 'images')
}

const btn = (name) => page.getByRole('button', { name, exact: false }).first()

async function buy(code, chip, tag) {
  await page.goto(APP + '/scanner')
  await wait(900)
  await btn('Taper le code').click()
  await wait(500)
  for (const d of code) await page.getByRole('button', { name: d, exact: true }).last().click()
  await page.getByText('Combien as-tu payé').waitFor()
  await wait(500)
  await btn(chip).click()
  await wait(400)
  await btn('Envoyer au vendeur').click()
  await wait(1200)
  if (tag) await shot(tag + '-attente')
  await record(tag + '-gain', 'Démo : valider', 2.4)
  await wait(1500)
  if (tag) await shot(tag + '-gain')
  await btn('Trop bien').click()
  await wait(600)
}

// 1. Accueil et inscription
await page.goto(APP + '/bienvenue')
await page.waitForLoadState('networkidle')
await wait(1200)
await shot('bienvenue')
await btn('Créer mon compte gratuit').click()
await page.getByPlaceholder('Koffi').fill('Ama')
await btn('Continuer').click()
await page.getByPlaceholder('90 12 34 56').fill('90123456')
await btn('Continuer').click()
await btn('Tokoin').click()
await wait(1300)
await page.keyboard.type('1234')
await wait(3500)
await btn('Découvrir les boutiques').click()
await page.waitForURL(APP + '/')
await page.waitForLoadState('networkidle')
await wait(800)
// Les 500 places fondateurs sont prises : un nouvel inscrit n'a pas le bonus de 500 F.
// On retire le bonus et l'avis qui l'annonce de l'état de la démo (dans le navigateur uniquement), puis on recharge.
await page.evaluate(() => {
  const k = 'bakko-demo-v1'
  const s = JSON.parse(localStorage.getItem(k))
  s.state.txs = s.state.txs.filter((t) => t.kind !== 'bonus')
  s.state.user.founder = false
  s.state.notices = []
  localStorage.setItem(k, JSON.stringify(s))
})
await page.reload()
await page.waitForLoadState('networkidle')
await wait(1500)
await shot('accueil')
await shot('accueil-long', { fullPage: true })

// 2. Scanner (l'écran caméra de la v1, scan-camera-a.png, est réutilisé)
await page.goto(APP + '/scanner')
await wait(1200)

// 3. Code du chevalet, montant tapé, envoi, validation (sans bonus fondateur)
await btn('Taper le code').click()
await wait(600)
for (const d of '2048') await page.getByRole('button', { name: d, exact: true }).last().click()
await page.getByText('Combien as-tu payé').waitFor()
await wait(700)
await shot('montant-0')
await page.getByRole('button', { name: '2', exact: true }).click()
await wait(350)
await shot('montant-2')
await page.getByRole('button', { name: '5', exact: true }).click()
await wait(350)
await shot('montant-25')
await page.getByRole('button', { name: '00', exact: true }).click()
await wait(700)
await shot('montant-2500')
await btn('Envoyer au vendeur').click()
await wait(1500)
await shot('attente')
await record('gain1', 'Démo : valider', 2.6)
await wait(1500)
await shot('gain1')
await btn('Trop bien').click()
await wait(900)
await shot('valide1')

// 4. Barbier et jus
await buy('3171', '2 500 F', 'barbier')
await buy('1236', '1 000 F', 'jus')

// 5. Gains, accueil, forfait
await page.goto(APP + '/gains')
await wait(1800)
await shot('gains')
await page.goto(APP + '/')
await wait(1800)
await shot('accueil-apres')
await page.goto(APP + '/gains/utiliser')
await wait(1200)
await shot('forfait')
await page.getByRole('button', { name: /(^|\s)200\s*F/ }).first().click()
await wait(700)
await shot('forfait-200')

await browser.close()
console.log('fini')
