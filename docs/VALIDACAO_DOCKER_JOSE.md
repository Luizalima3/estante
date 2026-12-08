# Validação local com Docker — 08/12/2026

Validação realizada por José, em uma cópia nova do repositório.

## Correções

* Dockerfile: copiar cada app mantendo sua própria pasta.
* Compose: ativar DEBUG para servir CSS na demonstração local.
* Testes: isolar a variável DJANGO\_SQLITE\_PATH sem alterar as configurações dos demais testes.

## Resultados observados

* Imagem construída e contêiner iniciado.
* Migrations e dados de demonstração carregados.
* Visual e registro de empréstimos conferidos no navegador.
* 113 testes passaram com --shuffle=2916744507, sem testes pulados.
* Cobertura: 100%, com 503 instruções e nenhuma instrução sem cobertura.
* CI do PR #9 aprovado nas verificações de push e pull request.
* Ruff check e Ruff format --check aprovados.
* Persistência confirmada manualmente após reiniciar o Docker: o empréstimo do livro "Teste" para Ana Leitora permaneceu salvo, com vencimento em 22/12/2026.
