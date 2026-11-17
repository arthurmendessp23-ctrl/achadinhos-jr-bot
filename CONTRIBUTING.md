# Contribuição

1. Crie uma branch curta, como `feat/limite-de-envio`.
2. Separe alterações por finalidade e valide o código com o [emulador](docs/operacao.md#diagnóstico-e-testes).
3. Abra um pull request com objetivo, mudanças, testes e impactos em dados ou configuração.

Use Conventional Commits com assunto em português do Brasil. Escreva um corpo quando for importante registrar a razão da mudança ou a forma de implantação.

```text
feat(fila): persiste ofertas no Cloud Firestore
fix(whatsapp): protege o envio contra duplicatas
docs(operacao): descreve a migração do SQLite
test(firebase): cobre concorrência na reserva de ofertas
```

Atualize `.env.example` e o guia de operação ao adicionar configuração. Use dados fictícios nos testes e mantenha credenciais, sessões, bancos exportados e logs fora dos commits.
