# Um Claude Code, cinco workers Codex
Demonstração independente para macOS ou Linux. Requer Python 3.9+, Git, Claude Code e Codex CLI instalados e autenticados. A execução real usa a conta configurada em cada CLI.

Clone o repositório e abra o Claude Code na raiz:

    git clone https://github.com/fernandodeandradebr/claude-codex-workers-frete.git
    cd claude-codex-workers-frete
    claude

Na sessão, peça: “Leia o projeto e proponha um plano para conferir uma fatura de frete. Mostre o exemplo de aceite antes de iniciar os cinco workers.” Depois de revisar: “Plano aprovado. Execute o lote e apresente o diff e os testes.”

As cinco funções começam por implementar. Os testes devem falhar antes do lote. O contrato usa inteiros não negativos para pesos em kg, tarifas, pedágios, tolerâncias e valores das faturas. A diferença pode ser negativa. Os valores são fictícios.

O launcher cria cinco worktrees e uma sexta de integração no mesmo commit. Cada worker roda em seu próprio processo, sem janela interativa. Para acompanhar um worker em outro terminal, rode tail -f sobre o arquivo .log correspondente no diretório de lote impresso. O launcher confere o escopo das alterações, roda os testes individuais e monta o patch combinado só depois de passar a suíte integrada. Inspecione o código antes de adotá-lo. Os controles de escopo verificam a entrega, e worktrees compartilham o repositório Git.

Para aplicar a entrega revisada na raiz, substitua CAMINHO pelo caminho impresso:

    git apply --check CAMINHO/revisao.patch
    git apply CAMINHO/revisao.patch
    python3 -m unittest -v

Cada nova execução cria um lote independente e volta a consumir créditos. Em falha, confira os logs e as worktrees antes de repetir. Para listar as árvores preservadas, use git worktree list.

Documentação: https://code.claude.com/docs/en/memory e https://developers.openai.com/codex/noninteractive/

![Fluxo de coordenação dos cinco workers e exemplo de aceite](docs/infografico.png)
