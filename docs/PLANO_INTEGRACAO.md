# Integração de leitor, bibliotecário e esteira

Preservar os commits originais de ambas as entregas e resolver a integração na branch de H4/H5, sem reescrever o histórico publicado.

Adotar os nomes loaned_at e returned_at usados na entrega de bibliotecário e suas migrations iniciais. Adaptar a consulta, renovação e dados de demonstração do leitor. Manter ambas as navegações e separar os endpoints por papel.

Converter bancos locais que já aplicaram a versão inicial de H4/H5: renomear as colunas antigas antes das demais alterações de schema, sem remover empréstimos ou contas. Validar a conversão em banco isolado e manter compatibilidade com instalação limpa.

Executar testes de ambas as partes juntos, regressão cruzada entre renovação e devolução, conferência de migrations, Ruff e cobertura. Conferir a esteira integrada e registrar separadamente eventuais verificações bloqueadas por dependências ou rede.
