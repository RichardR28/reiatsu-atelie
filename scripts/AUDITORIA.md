# Auditoria da wiki

Use Python 3.11 ou superior na raiz do repositório. Por padrão, a pasta pai contém release.json e game/. Para outra instalação, passe --raiz CAMINHO ao extrator.

    python -B scripts/extrair.py
    python -B scripts/comparar.py
    python -B scripts/comparar.py --anterior HEAD~1
    python -B scripts/test_auditoria.py

Os relatórios em dist-html/auditoria são substituídos a cada execução e ficam fora do Git.

- jogo.json contém versão, tamanhos, SHA-256, informações do cabeçalho PCK v3 e dados coletados. A conferência usa o manifesto local e o estado do patch. Não autentica a assinatura nem lê recursos internos do PCK.
- comparacao.json mostra contagens por seção e mudanças do Ateliê para a fonte. Sem fonte comparável significa que não houve validação de conteúdo.
- historico.json compara uma revisão Git com os JSON locais. Não representa uma atualização confirmada pelo jogo.

Para uma exportação legível, use python -B scripts/extrair.py --exportacao CAMINHO e execute novamente scripts/comparar.py. A versão informada é a da instalação. Confirme separadamente a procedência e a versão da exportação. Use uma pasta dedicada com arquivos completos de mesmo nome e estrutura dos JSON em app/. Arquivos ausentes ficam sem comparação. Campos ausentes em um arquivo fornecido contam como remoções. Itens usam id e relíquias usam a primeira coluna. Outras listas são comparadas integralmente. Nenhum guia é atualizado automaticamente.

O comparador também lista IDs presentes em lvl.spots e ausentes em lvl.mobs para revisão manual.

## Banco oficial

Na raiz do projeto, execute python -B scripts/oficial.py para baixar as páginas públicas de https://reiatsuonline.com/pt-br/database/ e gerar dist-html/auditoria/oficial.json e cruzamento.json. A fonte acompanha o site e pode divergir da versão instalada. A tabela de áreas reúne entradas distintas das etapas de evolução. A correspondência por nome não valida coordenadas ou níveis. Receitas são comparadas por ID, nível e XP. IDs repetidos no site mantêm um sufixo numérico.

Revise o relatório e execute python -B scripts/oficial.py --cache --gerar para substituir app/drops_oficiais.json com os dados em cache. Apenas itens e relíquias com ID e nome coincidentes recebem listas de drops. Execute python -X utf8 app/build.py para incorporar as listas à página. Nenhum desses comandos instala ou publica o aplicativo.

## Profissões e áreas de caça

Após revisar a coleta de oficial.py, rode na raiz do repositório

    python -B scripts/guias.py
    python -B app/build.py
    node scripts/test_guias.cjs

O primeiro comando regenera app/guias.json e dist-html/auditoria/exclusivos.json. Ele separa as relíquias da tabela de drops, preserva os cadastros locais e ignora somente receitas repetidas com o mesmo identificador e conteúdo. As áreas usam os intervalos de inimigos publicados no site. Não são recomendações de nível ideal ou cálculos de XP por hora.

O teste valida os dados e a sintaxe e prepara dist-html/auditoria/test.html. Ao abrir essa cópia no navegador, o teste de interface deve retornar GUIAS_OK. Distribua apenas dist-html/Reiatsu Atelie.html.

## Manutenção após patches

A manutenção é manual e só deve ser executada quando solicitada. Para executar na raiz do projeto, use python -B -X utf8 scripts/manutencao.py. A rotina exige Python 3.11+, Node.js e acesso ao banco oficial. Detecta a versão, o hash declarado do pacote e mudanças em release.json. Sem mudança, não baixa dados. Use --simular para validar com o cache sem publicar ou --forcar para repetir a coleta quando o site receber dados com atraso.

Os testes de dados e sintaxe rodam em pasta temporária. Se houver redução em uma tabela, confira a origem antes de atualizar. A cópia anterior do HTML fica em dist-html/Reiatsu Atelie.anterior.html. O relatório em dist-html/auditoria/manutencao.json registra a última atualização concluída. A revisão editorial das habilidades depende das notas oficiais e é feita manualmente, separada do script.

O planejador é incorporado ao guia de builds por app/build.py. Para verificar a interação, execute node scripts/test_progressao.cjs e abra dist-html/auditoria/tree.html no navegador. O resultado esperado é TREE_OK seguido da contagem de árvores.
