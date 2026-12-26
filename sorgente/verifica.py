#!/usr/bin/env python3
"""Verifica la pagina con Playwright (desktop 1440x900 e mobile 390x844).
Prima avvia un server dalla radice del repository:  python3 -m http.server 8765
Poi:  python3 sorgente/verifica.py   -> nessun errore JS, nessuna foto rotta, filtro vegetariano e invio funzionanti."""
import asyncio, datetime, sys
from playwright.async_api import async_playwright
URL = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8765/anteprima/index.html'
async def main():
    ok = True
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w, h, nm in [(1440, 900, 'desktop'), (390, 844, 'mobile')]:
            ctx = await b.new_context(viewport={'width': w, 'height': h}); pg = await ctx.new_page()
            errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(URL); await pg.wait_for_timeout(800)
            card = await pg.evaluate("document.querySelectorAll('main .card').length")
            if nm == 'mobile': await pg.evaluate("document.querySelector('.chips').scrollLeft=9999")
            await pg.click('.side [data-vf]' if nm == 'desktop' else '.chips [data-vf]'); await pg.wait_for_timeout(600)
            veg = await pg.evaluate("[...document.querySelectorAll('main .card')].filter(c=>c.style.display!=='none').length")
            await pg.click('#vx'); await pg.wait_for_timeout(200)
            rotte = await pg.evaluate("Promise.all([...document.querySelectorAll('.ph[style]')].map(e=>new Promise(r=>{const u=e.style.backgroundImage.slice(5,-2);const i=new Image();i.onload=()=>r(0);i.onerror=()=>r(u);i.src=u})))")
            rotte = [x for x in rotte if x]
            # flusso di invio: un prodotto, dati evento, riepilogo
            await pg.locator('main .card .add').first.click()
            if nm == 'mobile': await pg.click('#barInfo'); await pg.wait_for_timeout(300); await pg.click('#det [data-go]')
            else: await pg.click('#cart [data-go]')
            await pg.fill('#nome', 'Prova'); await pg.select_option('#evento', index=1); await pg.select_option('#modo', 'ritiro')
            # persone: parte da 0 ed è obbligatorio, senza persone non si va avanti
            await pg.click('#fm .cta'); await pg.wait_for_timeout(200)
            assert await pg.is_visible('#ePers'), 'manca l\'errore sulle persone'
            for _ in range(3): await pg.click('[data-pp="1"]')
            # data obbligatoria: vuota e passata fermano, sotto i 3 giorni avvisa soltanto, "Non ho ancora una data precisa" la sostituisce
            g = lambda n: (datetime.date.today() + datetime.timedelta(days=n)).isoformat()
            await pg.click('#fm .cta'); await pg.wait_for_timeout(200)
            assert await pg.is_visible('#eData'), 'manca l\'errore sulla data'
            if len(sys.argv) > 2: await pg.locator('#eData').scroll_into_view_if_needed(); await pg.screenshot(path=f'{sys.argv[2]}-{nm}-errore.png')
            await pg.fill('#data', g(-1)); await pg.click('#fm .cta')
            assert await pg.is_visible('#eData'), 'accetta una data passata'
            await pg.fill('#data', g(1)); await pg.dispatch_event('#data', 'change')
            assert await pg.is_visible('#uData') and not await pg.is_visible('#eData'), 'manca l\'avviso sul preavviso'
            if len(sys.argv) > 2: await pg.screenshot(path=f'{sys.argv[2]}-{nm}-urgente.png')
            await pg.click('#fm .cta'); await pg.wait_for_timeout(200)
            assert 'meno di 3 giorni di preavviso' in await pg.text_content('#riep')
            await pg.click('#b2'); await pg.fill('#data', g(10)); await pg.click('#fm .cta')
            t = await pg.text_content('#riep')
            assert '/'.join(reversed(g(10).split('-'))) + '\n' in t and 'preavviso' not in t
            await pg.click('#b2'); await pg.check('#noData')
            assert await pg.is_disabled('#data') and not await pg.is_visible('#uData')
            if len(sys.argv) > 2: await pg.screenshot(path=f'{sys.argv[2]}-{nm}-spunta.png')
            await pg.click('#fm .cta'); await pg.wait_for_timeout(300)
            assert 'Data: da definire' in await pg.text_content('#riep')
            await pg.click('#b2'); assert await pg.is_checked('#noData'); await pg.click('#fm .cta')
            riep = await pg.text_content('#riep') or ''
            print(f'{nm}: schede={card} vegetariane={veg} foto_rotte={rotte} errori={errs} riepilogo_ok={"Totale" in riep}')
            ok = ok and not errs and not rotte and 'Totale' in riep
            await ctx.close()
        await b.close()
    print('OK' if ok else 'PROBLEMI: non pubblicare')
    sys.exit(0 if ok else 1)
asyncio.run(main())
