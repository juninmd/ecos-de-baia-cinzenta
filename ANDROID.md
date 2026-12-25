# 📱 Celular: PWA e app Android

O site já funciona como **PWA** (instala pelo navegador). O app Android nativo é opcional e abre o mesmo site dentro de um WebView, com o Capacitor.

| | PWA | App Android |
| --- | --- | --- |
| Instalar | Navegador → menu → "Adicionar à tela inicial" | APK de teste ou Google Play |
| Novo capítulo | Aparece depois da publicação do site | Igual: o app abre o site publicado |
| Sem internet | Lê o que já foi aberto antes | Depende do cache do WebView; a primeira abertura pede internet |
| Precisa de | Nada | Android Studio e JDK 21 |

## Instalar o PWA

1. Abra <https://juninmd.github.io/ecos-de-baia-cinzenta/> no Chrome ou no Edge do celular.
2. Menu (⋮) → "Adicionar à tela inicial".

A opção não aparece? O site precisa estar em HTTPS (ou em `localhost`) e o service worker, registrado: veja o console do navegador.

### Testar no computador

```bash
pnpm docs:build
pnpm docs:preview          # http://localhost:4173
uv run --no-sync python -m pytest tests/test_pwa.py   # manifest, ícones, service worker e página offline
```

Pelo IP da rede (`http://192.168.1.X:4173`) o site abre no celular, mas não instala nem funciona offline: o navegador só libera isso em HTTPS ou `localhost`.

### Trocar os ícones do PWA

`pnpm icons:generate` regrava os 8 tamanhos em `docs/public/icons/` a partir da imagem na variável `source`, no fim de `scripts/generate_icons.py`. Aponte-a para um PNG quadrado de pelo menos 512 px: a imagem padrão (`cidade.jpg`) não é quadrada e sai achatada.

## App Android

Pré-requisitos: Node 22+, pnpm, JDK 21 e Android Studio com o SDK 36.

```bash
pnpm install
pnpm docs:build            # o Capacitor copia docs/.vitepress/dist
pnpm android:add           # só na primeira vez: cria a pasta android/ (fora do git)

pnpm android:build         # APK de teste em android/app/build/outputs/apk/debug/app-debug.apk
pnpm android:run           # instala no celular ligado por USB, com depuração ativada
pnpm android:open          # abre no Android Studio
```

O ícone do app nasce com o padrão do Capacitor. Para trocar, use no Android Studio: `app` → New → Image Asset.

### De onde vem o conteúdo

`server.url`, em `capacitor.config.json`, aponta para o site publicado. Por isso capítulo novo aparece sem gerar outro APK.

- **Desenvolver com o servidor local:** rode `pnpm docs:dev --host`, troque `url` por `http://SEU_IP:5173` e `cleartext` por `true`. Não faça commit dessa troca.
- **Levar o livro dentro do APK:** apague o bloco `server` e rode `pnpm android:build`. O app abre sem internet desde a primeira vez, mas cada capítulo novo exige outro APK.

A documentação do Capacitor diz que `server.url` é feito para desenvolvimento, não para produção. Antes de publicar na Play Store, prefira a segunda opção.

### Publicar na Google Play

1. Crie a chave uma vez e guarde fora do repositório. Se você a perder, não consegue mais assinar atualizações com ela.

   ```bash
   keytool -genkey -v -keystore ~/baia-cinzenta.keystore -alias baia-cinzenta -keyalg RSA -keysize 2048 -validity 10000
   ```

2. Aumente `versionCode` em `android/app/build.gradle` e gere o pacote assinado (AAB). As senhas vêm do ambiente, nunca de um arquivo do projeto:

   ```bash
   pnpm android:sync
   pnpm exec cap build android --androidreleasetype AAB \
     --keystorepath ~/baia-cinzenta.keystore --keystorealias baia-cinzenta \
     --keystorepass "$KEYSTORE_PASS" --keystorealiaspass "$KEY_PASS"
   ```

3. Envie o `.aab` em <https://play.google.com/console>.

Não há workflow que gere o APK: hoje o build do app é só local.
