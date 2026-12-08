# Validação local com Docker — 08/12/2026

Validação realizada por José, em uma cópia nova do repositório.

## Correções
- Dockerfile: copiar cada app mantendo sua própria pasta.
- Compose: ativar DEBUG para servir CSS na demonstração local.
- Testes: isolar a variável DJANGO_SQLITE_PATH sem alterar as configurações dos demais testes.

## Resultados observados
- Imagem construída e contêiner iniciado.
- Migrations e dados de demonstração carregados.
- Visual e registro de empréstimos conferidos no navegador.
- 113 testes passaram com --shuffle=2916744507, sem testes pulados.
- Cobertura: 100%, com 503 instruções e nenhuma descoberta.
- Ruff check aprovado.

A execução do CI desta correção ainda precisa ser conferida.
A persistência de um empréstimo criado após reiniciar o contêiner ainda precisa ser verificada.
