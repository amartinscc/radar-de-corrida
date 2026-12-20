# Kit Parceria do Radar · modelo v3 (aprovado pelo Leandro em 20/12/2026)
# Layout: 2/3 de cima divididos ao meio (esquerda: logo do Radar + selo + logo do parceiro; direita: a Aline correndo em sombra malva);
# 1/3 de baixo: nome do parceiro, frase, local, "Veja na aba Parceiros · radardecorrida.com.br" e @radardecorrida · @amartinscc.
# No story fica uma faixa livre embaixo para a figurinha de link (https://radardecorrida.com.br/#parceiro=<slug>).
# Uso: python3 src/kit-parceiro/gerar.py --nome "Canto dos Pássaros" --logo caminho/logo.png --frase "Meu refúgio pós-treino" \
#        --local "Pousada · Vargem Grande (RJ)" [--selo "NOVO PARCEIRO DO RADAR"] [--saida pasta]
# Gera <saida>/Kit <nome> - story.jpg (1080x1920) e - post.jpg (1080x1350). Precisa de Chrome + Playwright.
import argparse, asyncio, html, pathlib, shutil, tempfile
from PIL import Image, ImageChops
from playwright.async_api import async_playwright
AQUI = pathlib.Path(__file__).resolve().parent
V = {'story': (1920, '--h:1920px;--top:1280px;--lh:110px;--ps:27px;--lw:400px;--g:60px;--fx:60%;--hs:96px;--psub:42px;--pl:30px;--pf:29px;--fg:30px;--bt:20px;--bb:300px'),
     'post':  (1350, '--h:1350px;--top:900px;--lh:82px;--ps:22px;--lw:300px;--g:38px;--fx:60%;--hs:84px;--psub:38px;--pl:28px;--pf:26px;--fg:24px;--bt:0px;--bb:0px')}
def recorta(src, dst):
    im = Image.open(src).convert('RGB')
    bb = ImageChops.difference(im, Image.new('RGB', im.size, (255, 255, 255))).convert('L').point(lambda p: 255 if p > 18 else 0).getbbox()
    (im.crop(bb) if bb else im).save(dst)
async def main(a):
    out = pathlib.Path(a.saida); out.mkdir(parents=True, exist_ok=True)
    tmp = AQUI / '_logo_tmp.png'; recorta(a.logo, tmp)
    s = (AQUI / 'modelo.html').read_text(encoding='utf-8')
    for k, v in {'__NOME__': a.nome, '__FRASE__': a.frase, '__LOCAL__': a.local, '__SELO__': a.selo}.items(): s = s.replace(k, html.escape(v))
    s = s.replace('__LOGO__', tmp.name)
    pg_path = AQUI / '_kit_tmp.html'; pg_path.write_text(s, encoding='utf-8')
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=shutil.which('google-chrome') or None, args=['--no-sandbox', '--allow-file-access-from-files'])
        for fmt, (h, css) in V.items():
            pg = await b.new_page(viewport={'width': 1080, 'height': h})
            await pg.goto(pg_path.as_uri()); await pg.evaluate(f"document.documentElement.setAttribute('style','{css}')")
            await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(500)
            png = out / f'_{fmt}.png'; await pg.screenshot(path=str(png))
            Image.open(png).convert('RGB').save(out / f'Kit {a.nome} - {fmt}.jpg', quality=92); png.unlink()
        await b.close()
    pg_path.unlink(); tmp.unlink()
    print('ok:', out)
if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--nome', required=True); ap.add_argument('--logo', required=True)
    ap.add_argument('--frase', default='Parceiro do Radar de Corrida'); ap.add_argument('--local', default='')
    ap.add_argument('--selo', default='NOVO PARCEIRO DO RADAR'); ap.add_argument('--saida', default='.')
    asyncio.run(main(ap.parse_args()))
