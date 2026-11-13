# Rancho Luiz Borges, site em Streamlit

## O que tem nesta pasta

- `app.py`: o site inteiro.
- `fotos/`: as fotos e o vídeo usados no site.
- `.streamlit/config.toml`: cores e fontes do site. A pasta começa com ponto e pode ficar oculta no seu computador. Ela precisa ir junto quando você publicar.
- `requirements.txt`: o que precisa ser instalado.

## Trocar os dados do rancho

Abra o `app.py` e edite o bloco `CONFIG`, logo no início:

- `whatsapp`: número com 55 + DDD, só dígitos. Exemplo: `5537999998888`.
- `telefone`: o número do jeito que aparece no site. Exemplo: `(37) 99999-8888`.
- `diaria_semana`, `diaria_fim_de_semana` e `limpeza`: preencha com os valores, por exemplo `900`. Enquanto estiverem como `None`, o formulário pede o valor pelo WhatsApp em vez de mostrar uma estimativa.

Para trocar uma foto, substitua o arquivo em `fotos/` mantendo o mesmo nome. Para mudar as legendas ou a ordem do visualizador, edite a lista `FOTOS`.

## Rodar no computador

Precisa do Python 3.10 ou mais novo.

```
pip install -r requirements.txt
streamlit run app.py
```

O site abre no navegador em `http://localhost:8501`.

## Publicar de graça no Streamlit Community Cloud

1. Crie uma conta no GitHub (github.com), se ainda não tiver.
2. Crie um repositório novo, por exemplo `rancho-luiz-borges`, e envie todos os arquivos desta pasta, incluindo `.streamlit/` e `fotos/`.
3. Entre em share.streamlit.io com a conta do GitHub.
4. Clique em "Create app", escolha o repositório, a branch `main` e o arquivo `app.py`.
5. Escolha o endereço do site, por exemplo `rancholuizborges.streamlit.app`, e clique em "Deploy".

Depois disso, toda alteração enviada ao GitHub atualiza o site sozinha.

Apps gratuitos entram em modo de espera quando ficam um tempo sem visitas. O próximo visitante vê um botão para acordar o app, e isso leva alguns segundos.
