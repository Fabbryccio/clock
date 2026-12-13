# Aplicação de relógio para Windows

## 1. Objetivo e estado da especificação

Desenvolver uma aplicação de relógio analógico para Windows 11 na arquitetura x64, com interface semelhante à de um relógio de parede clássico: mostrador circular, números de 1 a 12 e ponteiros distintos de horas, minutos e segundos. O relógio deve ser legível, redimensionável e acompanhar a hora local do computador.

As decisões estabelecidas estão resumidas na seção 2 e detalhadas nos requisitos abaixo. Os demais valores e comportamentos propostos compõem a base para discussão da versão inicial; os pontos ainda em aberto estão reunidos na seção 9.

<img src="clock.svg" alt="Exemplo de face do relógio analógico, com números de 1 a 12 e três ponteiros" width="200">

Figura 1. Referência visual do mostrador. A ilustração orienta a aparência; os comportamentos são definidos pelos requisitos abaixo.

## 2. Decisões existentes e escopo

Decisões estabelecidas para a versão inicial:

- Plataforma Windows 11 na arquitetura x64 (Intel/AMD de 64 bits), linguagem Python e interface gráfica com PySide6. O suporte a ARM64 fica fora do escopo da versão inicial.
- Base inicial de desenvolvimento: Python 3.15.3 x64 e PySide6 6.12.1, sujeita à validação do empacotamento conforme a seção 5.
- Área útil inicial de 320 × 320 unidades lógicas e mínima de 200 × 200 unidades lógicas, sem incluir barra de título e bordas da janela.
- Aparência clássica baseada em `clock.svg`: mostrador branco, aro escuro, números e marcações pretos, ponteiros de horas e minutos escuros e ponteiro de segundos vermelho. Os detalhes estão definidos em RF-01.
- Desenvolvimento orientado a objetos.
- Documentação do código compatível com Doxygen.
- Testes unitários das regras e responsabilidades das classes.
- Desenho vetorial, leitura da hora do sistema e ponteiro de segundos em passos de um segundo.
- Opção de manter a janela sempre no topo.
- Moldura padrão do Windows visível durante a interação e ocultada automaticamente em repouso, quando somente a face circular e seu aro ficam visíveis.
- Configurações em menu de contexto, acessível por botão direito sobre a face ou por Shift+F10 com o relógio em foco. Preferências válidas apenas durante a execução, sem persistência.
- Distribuição com as dependências necessárias, sem exigir instalação separada do Python.
- Empacotamento com PyInstaller em modo `onedir`, gerando um pacote portátil ZIP e um instalador por usuário com Inno Setup, coordenados por scripts PowerShell conforme a seção 7.

O escopo da versão inicial inclui uma janela com moldura padrão durante a interação e aparência de relógio de parede em repouso, um único relógio no fuso local, redimensionamento, o menu descrito em RF-08 e as duas formas de distribuição da seção 7. Não inclui alarmes, cronômetro, contagem regressiva, múltiplos fusos, sincronização própria pela internet, inicialização com o Windows, bandeja do sistema, temas configuráveis ou movimento contínuo dos segundos. Esses recursos poderão ser avaliados em versões futuras.

A descrição textual da hora para leitores de tela fica fora do escopo desta versão. Permanecem os requisitos já definidos de legibilidade, contraste e operação do menu por teclado.

## 3. Requisitos funcionais e critérios de aceite

Os identificadores permitem relacionar implementação, testes e eventuais alterações de escopo.

### RF-01 — Mostrar o relógio analógico

A aplicação deve exibir um mostrador circular com todos os números de 1 a 12 nas posições convencionais, além dos ponteiros de horas, minutos e segundos. O ponteiro de horas deve ser menor que o de minutos; o de segundos deve ser distinguível também por espessura ou forma, sem depender apenas da cor.

A aparência deve seguir a referência visual de [clock.svg](clock.svg), com as seguintes características:

| Elemento | Aparência definida |
| --- | --- |
| Mostrador | Fundo branco, mantido também quando o Windows estiver em modo escuro. |
| Aro externo | Preto ou cinza muito escuro, com espessura proporcional ao mostrador. |
| Números | Algarismos arábicos de 1 a 12, pretos, em Arial negrito, como na referência. |
| Marcações | 60 posições de minuto com traços pretos; os 12 traços correspondentes às horas devem ser mais espessos. |
| Ponteiro das horas | Preto ou quase preto, mais curto que o dos minutos. |
| Ponteiro dos minutos | Preto ou quase preto, mais longo que o das horas. |
| Ponteiro dos segundos | Vermelho `#C81022`, fino e com prolongamento atrás do centro, como na referência. |
| Centro | Tampa circular escura com pequeno detalhe cinza. |
| Margens externas ao círculo | Brancas quando a moldura estiver visível; transparentes em repouso, conforme RF-06, inclusive em janelas retangulares. |

As formas e proporções devem acompanhar o SVG, respeitando a legibilidade nos tamanhos definidos em RF-05. Os gradientes do aro e as sombras dos ponteiros presentes na referência são acabamentos opcionais e podem ser simplificados ou omitidos caso prejudiquem a leitura no tamanho mínimo.

**Aceite:** ao abrir a aplicação, a aparência é coerente com o SVG e com as características acima. Nos tamanhos inicial e mínimo, os números e os três ponteiros ficam visíveis, legíveis e sem cortes. A sobreposição natural entre ponteiros e destes sobre os números é permitida. A hora atual deve aparecer assim que a janela for exibida, sem aguardar o primeiro disparo do temporizador.

### RF-02 — Usar a hora local do Windows

A fonte de verdade deve ser a hora local fornecida pelo sistema operacional, incluindo suas configurações de fuso e horário de verão. Cada atualização deve obter uma única amostra de data e hora e calcular todos os ponteiros a partir dela. O temporizador deve apenas solicitar atualizações; a aplicação não deve manter a hora somando segundos aos valores anteriores.

**Aceite:** mudanças manuais de hora, mudanças de fuso e retomada após suspensão são refletidas na atualização seguinte, sem acumular desvio nem reproduzir os segundos que passaram. Não deve haver consulta de rede para determinar a hora.

### RF-03 — Calcular corretamente os ângulos

Os ângulos devem crescer no sentido horário, com 0° na posição do número 12. Para a versão inicial, considerar horas de 0 a 23, minutos de 0 a 59 e segundos inteiros de 0 a 59, desprezando as frações de segundo:

```text
ângulo dos segundos = 6 × segundos
ângulo dos minutos  = 6 × (minutos + segundos / 60)
ângulo das horas    = 30 × ((horas mod 12) + minutos / 60 + segundos / 3600)
```

Os ângulos devem permanecer no intervalo de 0° inclusive a 360° exclusive. O avanço gradual das horas e dos minutos significa considerar essas frações em cada atualização; não exige animação entre atualizações.

**Aceite:** às 03:15:30, os ângulos de horas, minutos e segundos são, respectivamente, 97,75°, 93° e 180°. Às 00:00:00 e às 12:00:00, todos são 0°. As transições de minuto, hora e dia não provocam posições inválidas.

### RF-04 — Atualizar os segundos em passos discretos

O ponteiro de segundos deve representar o segundo inteiro atual, sem animação contínua. Em operação normal, o mostrador deve acompanhar cada mudança de segundo. A implementação pode verificar a hora com frequência maior que uma vez por segundo para reduzir o atraso visual, sem redesenhar continuamente quando não houver mudança visual.

**Aceite:** durante um minuto de observação com a aplicação responsiva, o ponteiro acompanha a sequência de segundos do sistema. Após um bloqueio temporário da interface, deve saltar diretamente para a hora atual na próxima atualização.

### RF-05 — Redimensionar sem deformar o mostrador

O mostrador, os ponteiros e as marcações devem ser desenhados como elementos vetoriais. O círculo deve ficar centralizado e manter suas proporções, usando a menor dimensão da área disponível; uma janela retangular pode deixar margens. Textos, espessuras e comprimentos devem acompanhar a escala do mostrador.

A janela deve abrir com área útil de 320 × 320 unidades lógicas e permitir redução até o mínimo de 200 × 200 unidades lógicas. Essas medidas não incluem a barra de título nem as bordas da janela. Os tamanhos estão definidos; o protótipo visual deve verificar a legibilidade e o dimensionamento dos elementos nesses limites.

A área útil é a referência de dimensionamento nos dois estados da janela. Exibir ou ocultar a moldura não deve redimensionar nem deslocar a face do relógio; o estado sem moldura deve preservar a geometria da área útil, tornando transparentes as regiões externas ao círculo.

**Aceite:** nos tamanhos mínimo e inicial e em uma janela retangular de 600 × 400 unidades lógicas, o círculo permanece circular e os números ficam legíveis e sem cortes. O desenho deve continuar nítido nas escalas de tela previstas em RNF-02 e preservar sua posição e tamanho durante as transições de RF-06.

### RF-06 — Controlar a janela

A janela deve permitir mover, minimizar, restaurar, redimensionar e fechar pelos controles convencionais do Windows quando a moldura estiver visível. A moldura, a barra de título e seus botões devem utilizar a aparência padrão do Windows, sem substituir esses controles por imitações desenhadas pela aplicação.

O comportamento deve ter dois estados:

| Estado | Aparência e interação |
| --- | --- |
| Em repouso | Somente o mostrador circular, seus elementos e o aro ficam visíveis. Moldura e barra de título ficam ocultas; todas as regiões externas ao círculo ficam transparentes e não bloqueiam cliques nas janelas atrás. |
| Em interação | A moldura padrão, a barra de título e seus controles ficam visíveis. As margens externas ao círculo na área útil ficam brancas. |

Regras de transição:

- No modo automático, mostrar a moldura ao entrar com o cursor na face ou no aro, sem exigir clique nem ativar a janela ou roubar o foco de outra aplicação apenas pela passagem do mouse.
- Manter a moldura visível enquanto o cursor estiver sobre a face, o aro, as margens brancas, a barra de título ou as bordas da janela.
- Ocultar a moldura 500 ms após o cursor sair de toda a janela, desde que não haja menu aberto, movimentação ou redimensionamento em andamento. Se o cursor retornar antes desse prazo, cancelar a ocultação.
- Durante um menu aberto, movimentação ou redimensionamento, manter a moldura visível mesmo que o cursor saia da janela. Ao terminar a interação fora da janela, iniciar novamente o prazo de 500 ms.
- Com “Manter moldura visível” habilitado, manter o estado de interação independentemente da posição do cursor. Ao desabilitar a opção, retomar as regras do modo automático.
- Ao abrir ou restaurar a janela, avaliar a posição do cursor e a preferência de moldura para determinar o estado, sem exigir um movimento adicional do mouse.
- A alternância deve preservar o centro e o diâmetro visíveis do relógio, o estado de sempre no topo e o foco existente. Não deve provocar cintilação perceptível nem ciclos repetidos de exibição e ocultação com o cursor parado.

**Aceite:** verificar as transições acima, incluindo a passagem da face para a barra de título e para os botões, o retorno antes dos 500 ms e a saída durante movimentação ou redimensionamento. Em repouso, verificar a transparência e o clique nas áreas externas ao círculo, inclusive nas margens de uma janela retangular. Minimizar e restaurar não altera a precisão do relógio; restaurar exibe a hora atual na próxima atualização. Fechar a janela encerra o processo da aplicação, incluindo seus temporizadores, sem mantê-lo na bandeja ou em segundo plano. A solução técnica para alternar a moldura nativa deve ser validada pelo protótipo da seção 5.

### RF-07 — Alternar “Sempre no topo”

A aplicação deve oferecer o item marcável “Sempre no topo” no menu descrito em RF-08. O padrão é desabilitado a cada abertura. A alteração deve ter efeito sem reiniciar a aplicação e preservar posição, tamanho e visibilidade da janela. O estado habilitado deve continuar valendo quando a moldura estiver oculta; a ocultação afeta apenas a apresentação dos controles.

**Aceite:** com a opção habilitada, o relógio permanece acima de janelas comuns de outras aplicações nos dois estados de RF-06; ao desabilitá-la, volta ao comportamento normal. O comando deve ser operável tanto por mouse quanto pelo menu acessível por teclado em RF-08. A garantia não abrange telas seguras do Windows nem aplicações em tela cheia exclusiva.

### RF-08 — Acessar configurações pelo menu de contexto

O botão direito sobre a face ou o aro deve abrir um menu de contexto. Com o relógio em foco, Shift+F10 deve abrir o mesmo menu, mesmo que a moldura esteja oculta. A aplicação deve continuar acessível pelo mecanismo convencional de alternância de janelas do Windows para permitir esse acesso por teclado.

| Item | Tipo e comportamento | Padrão ao abrir a aplicação |
| --- | --- | --- |
| Sempre no topo | Item marcável que controla RF-07. | Desmarcado. |
| Manter moldura visível | Item marcável que desativa a ocultação automática enquanto estiver marcado, conforme RF-06. | Desmarcado, usando o modo automático. |
| Sair | Comando que encerra a aplicação, com o mesmo efeito de fechar a janela. | Não se aplica. |

Não deve haver checkbox permanente na face nem controles de configuração visíveis em repouso. Antes de exibir o menu, mostrar a moldura e mantê-la visível até o fechamento do menu, mesmo que o cursor saia da janela. Após fechá-lo, respeitar a opção “Manter moldura visível”; no modo automático, manter a moldura se o cursor estiver sobre a janela ou iniciar o prazo de 500 ms se estiver fora.

O menu deve permitir navegação e ativação por teclado e fechamento por Esc sem alterar preferências. Os estados marcados devem refletir os valores em uso. As preferências valem apenas durante a execução e retornam aos padrões ao reabrir a aplicação.

**Aceite:** abrir e operar o mesmo menu pelo botão direito e por Shift+F10, partindo dos dois estados de RF-06. Confirmar a moldura visível durante o menu, a aplicação imediata dos itens, o fechamento por Esc, a retomada correta da ocultação automática e a restauração dos padrões em uma nova execução. “Sair” deve encerrar o processo.

## 4. Requisitos não funcionais

| ID | Requisito proposto | Forma de verificação |
| --- | --- | --- |
| RNF-01 | A interface deve permanecer responsiva e evitar processamento em espera ocupada. Em operação normal, a diferença entre a hora obtida do sistema e a exibida deve ficar abaixo de um segundo. | Comparar as amostras do sistema e as atualizações durante pelo menos 60 segundos no ambiente de referência; registrar ambiente e maior atraso observado. Suspensão e bloqueios são tratados por RF-02 e RF-04. |
| RNF-02 | O desenho deve respeitar a escala de exibição do Windows e continuar utilizável ao mover a janela entre monitores com escalas diferentes. | Verificar escalas de 100%, 150% e 200%, inclusive a troca entre monitores quando disponível; registrar cenários não executados. |
| RNF-03 | O mostrador deve ter contraste suficiente para leitura; opções devem possuir rótulos claros e navegação por teclado. | Inspeção nos tamanhos mínimo e inicial; acesso por alternância de janelas e Shift+F10; operação dos itens marcáveis e de “Sair” pelo teclado; fechamento do menu por Esc; verificação de que os ponteiros não dependem apenas da cor para identificação. |
| RNF-04 | A aplicação deve funcionar sem conexão com a internet e sem privilégios de administrador em uso normal. | Executar o pacote em conta comum e com a rede indisponível. |
| RNF-05 | A versão inicial não deve coletar ou transmitir dados de uso. | Revisar dependências e código da aplicação para confirmar ausência de telemetria adicionada e chamadas de rede. |
| RNF-06 | O código deve separar cálculo dos ângulos, obtenção da hora e apresentação, permitindo testar a lógica sem abrir uma janela. | Revisão da estrutura e execução dos testes com uma fonte de hora controlada. |
| RNF-07 | Classes, métodos públicos e regras de cálculo devem ter documentação compatível com Doxygen, incluindo parâmetros, retornos e convenções de ângulo. | Gerar a documentação e verificar as páginas dessas interfaces. |
| RNF-08 | Em repouso, o consumo médio de CPU deve ser de até 1% da capacidade total do computador. | Medir o pacote distribuído pelo procedimento abaixo, normalizando a medição pela capacidade total dos processadores lógicos. |
| RNF-09 | O consumo de memória privada do processo deve ser de até 200 MB durante o uso normal, após a estabilização inicial. | Registrar a maior amostra de memória privada nos ensaios de repouso e interação descritos abaixo; não usar memória de trabalho como substituta dessa métrica. |
| RNF-10 | A memória não deve apresentar crescimento contínuo após a estabilização, incluindo o uso repetido do menu e a alternância da moldura. | Examinar a série temporal no ensaio adicional de 15 minutos e verificar se a memória se estabiliza em um patamar, sem aumento persistente a cada repetição das mesmas operações. |

### Consumo de recursos e procedimento de medição

Os limites de RNF-08 e RNF-09 são o orçamento inicial acordado, ainda não medido pelo projeto; não representam uma estimativa de consumo já comprovada. A implementação deve utilizar temporizadores, sem ciclos de espera ocupada, e evitar redesenhos quando não houver mudança visual, preservando a atualização correta dos segundos e da moldura.

As medições devem ser feitas no pacote distribuído para Windows 11 x64, sem depurador, no ambiente de referência, seguindo este procedimento:

1. Registrar processador, quantidade de processadores lógicos, memória RAM, edição/versão/compilação do Windows, versão do pacote e ferramenta de medição utilizada.
2. Abrir o relógio no tamanho inicial de 320 × 320 e aguardar um minuto para estabilização.
3. Com o relógio visível, sem interação, cursor fora da janela, moldura oculta e outras aplicações ociosas, coletar CPU e memória privada por cinco minutos, com amostras a cada segundo. O relógio deve continuar atualizando normalmente; “repouso” não significa processo suspenso nem janela minimizada.
4. Calcular a média de CPU no intervalo e registrar a maior amostra de memória privada. O percentual de CPU deve se referir à capacidade total do computador, e não a um único núcleo. Para memória, considerar 200 MB como 200.000.000 bytes e documentar a conversão se a ferramenta usar outra unidade.
5. Executar um ensaio adicional de 15 minutos após a estabilização, incluindo ciclos repetidos de abrir/fechar o menu, exibir/ocultar a moldura e alternar as duas preferências, com períodos de repouso entre os ciclos. Registrar a sequência e os intervalos usados para permitir repetir o ensaio. Coletar memória privada a cada segundo, verificar o limite de RNF-09 e analisar a estabilidade exigida em RNF-10. O limite de CPU em repouso não se aplica aos intervalos de interação.
6. Registrar os resultados antes da distribuição inicial. Caso um limite seja ultrapassado ou haja crescimento persistente de memória, investigar a causa antes de otimizar ou revisar a meta; qualquer revisão deve ter justificativa registrada nesta especificação e nova validação.

Variações transitórias de memória não caracterizam, isoladamente, crescimento contínuo; o relatório deve apresentar a série temporal e justificar a conclusão sobre sua estabilização. O tempo de abertura pode ser registrado como informação de diagnóstico, sem limite numérico de aceite nesta versão.

## 5. Diretrizes técnicas e avaliação de viabilidade

### Versões de Python e PySide6

Utilizar as versões estáveis mais recentes de Python e PySide6 compatíveis entre si e com o empacotamento para Windows 11 x64. A base inicial acordada em 12/12/2026 é **Python 3.15.3 x64 e PySide6 6.12.1**, sujeita à validação do pacote. Referências da seleção: [versões de Python para Windows](https://www.python.org/downloads/windows/) e [PySide6 no PyPI](https://pypi.org/project/PySide6/).

As versões exatas do interpretador e de todas as dependências devem ser registradas e fixadas para permitir builds reproduzíveis. A política de adotar versões recentes se aplica à seleção e às atualizações deliberadas; cada build deve usar as versões fixadas, sem buscar automaticamente novas versões.

A compatibilidade com o PyInstaller deve ser validada no início do desenvolvimento, gerando um pacote mínimo em modo `onedir` com PySide6 e executando-o em Windows 11 x64 sem Python instalado. A base acordada ainda não representa uma combinação validada pelo projeto. Caso a validação identifique incompatibilidade, a combinação substituta e sua justificativa devem ser registradas nesta especificação.

Atualizações posteriores de Python ou PySide6 devem passar pelos testes e pela validação do pacote antes de serem incorporadas. Versões de pré-lançamento não integram a base de distribuição.

### Desenho e organização do código

Python e PySide6 são decisões de tecnologia. O uso de QPainter é uma proposta a validar em um protótipo, e não um comportamento exigido do usuário. O protótipo deve demonstrar o mostrador vetorial, os ponteiros, o redimensionamento e a legibilidade nas escalas previstas. A decisão e suas limitações devem ser registradas antes de consolidar a implementação.

O protótipo também deve validar a alternância entre moldura nativa e face circular isolada no Windows 11 x64, a transparência externa, a passagem de cliques nas regiões transparentes e a preservação de foco, posição e tamanho. Deve testar os controles nativos, o prazo de ocultação, o menu aberto fora da janela, a interação com sempre no topo e a troca entre monitores com escalas diferentes. O comportamento de RF-06 e RF-08 está decidido; a técnica para implementá-lo ainda precisa dessa validação. Caso o protótipo não atenda aos critérios, registrar a limitação e revisar a solução antes de consolidá-la, sem substituir silenciosamente a moldura nativa por controles próprios.

Responsabilidades sugeridas, sem impor nomes de classes:

- **Fonte de hora:** fornecer uma amostra consistente da hora local; permitir substituição por uma fonte controlada nos testes.
- **Cálculo:** converter a amostra em ângulos, sem depender da interface gráfica.
- **Mostrador:** desenhar a face e os ponteiros a partir dos ângulos e do tamanho disponível.
- **Janela e atualização:** gerenciar a atualização da hora, o ciclo de vida, os estados da moldura, o prazo de ocultação, o menu e as preferências da execução. O controle da moldura não deve alterar a fonte de hora nem interromper a atualização do relógio.

Na versão inicial, tamanho, posição e preferências de “Sempre no topo” e “Manter moldura visível” não são persistidos entre execuções. Uma nova execução usa a área útil de 320 × 320 e ambos os itens desmarcados. Caso a persistência seja incluída posteriormente, será necessário especificar o comportamento diante de arquivos inválidos e de monitores removidos, para evitar abrir a janela fora da área visível.

## 6. Estratégia de validação

Os testes devem verificar comportamentos e regras, sem exigir um teste separado para cada método trivial.

| Tipo | Cobertura mínima | Requisitos relacionados |
| --- | --- | --- |
| Unitário | Ângulos em 00:00:00, 03:15:30, 06:30:00, 12:00:00 e 23:59:59; equivalência entre horários separados por 12 horas; ângulos dentro do intervalo definido. Comparar valores decimais com tolerância numérica explícita. | RF-03 |
| Integração com hora controlada | Avanço de um segundo; viradas de minuto e dia; salto para frente e para trás; troca da hora local fornecida pela fonte; atualização atrasada sem soma de incrementos. | RF-02, RF-04 |
| Integração da interface | Exibição inicial, atualização com uma única amostra, regras de transição da moldura com tempo controlado, cancelamento da ocultação, manutenção durante menu e operações, itens marcáveis, padrões de nova execução e encerramento por janela ou menu. | RF-01, RF-02, RF-06 a RF-08 |
| Inspeção no Windows | Geometria e legibilidade em tamanhos e escalas previstos; moldura nativa e seus controles; ausência de cintilação e deslocamentos; transparência e cliques externos ao círculo; foco e teclado; menu por mouse e Shift+F10; topo com e sem moldura; minimizar/restaurar; alteração real da hora/fuso em ambiente de teste e suspensão/retomada. | RF-01 a RF-08, RNF-01 a RNF-04 |
| Validação da distribuição | Extrair o ZIP e executar o relógio; instalar por usuário, abrir pelo atalho do menu Iniciar e desinstalar; verificar o atalho opcional da área de trabalho. Usar Windows 11 x64 limpo, sem Python instalado, conta comum e sem rede; incluir os estados da moldura, transparência, menu e configurações nas duas formas de distribuição. Conferir checksums e comportamento dos scripts diante de falhas. | RF-01, RF-06 a RF-08, RNF-04, RD-01 a RD-07 |
| Medição de recursos no pacote | Estabilização de um minuto, medição em repouso por cinco minutos e ensaio adicional de estabilidade por 15 minutos, conforme a seção 4; registrar ambiente, ferramenta, média de CPU, pico amostrado de memória privada e série temporal de memória. | RNF-08 a RNF-10 |

Testes automatizados não devem alterar o relógio do computador de desenvolvimento. Alterações reais da hora e do fuso devem ocorrer somente em ambiente de teste apropriado, como uma máquina virtual. A fonte controlada cobre esses cenários na automação.

## 7. Distribuição e documentação do projeto

- **RD-01 — Pacote independente:** gerar a aplicação x64 para Windows 11 com PyInstaller em modo `onedir`, incluindo o interpretador Python, as bibliotecas Qt/PySide6, seus plugins necessários e os recursos da aplicação. O executável deve se chamar `clock.exe` e abrir sem janela de console. A execução deve dispensar instalação prévia de Python e acesso à rede. O ZIP e o instalador devem usar a mesma pasta de aplicação gerada pelo build. Um executável portátil em arquivo único (`onefile`) não integra esta versão.
- **RD-02 — Reprodução do build:** registrar e fixar as versões exatas de Python, PySide6, PyInstaller, Inno Setup e demais dependências e ferramentas, conforme a seção 5. Versionar as configurações do PyInstaller e o script de instalação do Inno Setup. Documentar os pré-requisitos, a preparação do ambiente e os comandos de execução, testes, geração da documentação, build e deploy. O projeto deve permitir reproduzir o pacote a partir dessas instruções.
- **RD-03 — Compatibilidade declarada:** o ambiente de suporte da versão inicial é Windows 11 x64. Registrar a edição, a versão e o número de compilação do Windows 11 usados na validação do pacote. Não declarar como validado um ambiente não testado.
- **RD-04 — Identificação da entrega:** identificar a versão do pacote e registrar suas limitações conhecidas. Incluir os avisos e as licenças exigidos pelas dependências distribuídas.
- **RD-05 — Artefatos de distribuição:** gerar `clock-<versão>-windows-x64.zip`, contendo a pasta completa da aplicação portátil, e `clock-<versão>-windows-x64-setup.exe`, contendo o instalador Inno Setup. O ZIP deve permitir uso após extração, sem instalação. Produzir um arquivo de checksums SHA-256 para ambos os artefatos finais. A versão informada aos scripts deve identificar de forma consistente os artefatos e o instalador.
- **RD-06 — Instalação por usuário:** o instalador deve instalar no perfil do usuário atual, sem solicitar privilégios de administrador, e incluir todos os arquivos necessários para uso offline. Deve criar um atalho no menu Iniciar, oferecer um atalho opcional na área de trabalho e permitir desinstalação pelos mecanismos do Windows. A desinstalação deve remover os arquivos e atalhos criados pelo instalador. Não deve adicionar inicialização automática com o Windows.
- **RD-07 — Automação do build e deploy:** implementar os scripts PowerShell descritos abaixo. O build deve ser executado no Windows com Python x64. Os scripts devem verificar pré-requisitos e versões fixadas, interromper o processo e retornar código diferente de zero diante de falha. Uma falha em testes, empacotamento ou geração do instalador não deve ser apresentada como uma entrega concluída.

### Scripts e fluxo de geração

| Arquivo previsto | Responsabilidade |
| --- | --- |
| `scripts/build.ps1` | Aceitar a versão da entrega como parâmetro; verificar o interpretador x64 e as versões exigidas; preparar ambiente virtual isolado com dependências fixadas; executar os testes automatizados; gerar a pasta `onedir` com `clock.exe`, dependências, recursos e licenças. |
| `scripts/deploy.ps1` | Aceitar a versão da entrega como parâmetro; chamar o build e somente prosseguir se houver sucesso; gerar o ZIP da pasta completa, compilar o instalador com Inno Setup e gerar os checksums SHA-256 dos artefatos finais. |
| Configuração do PyInstaller | Definir entrada da aplicação, recursos, plugins necessários, modo `onedir` e execução sem console. Deve estar versionada no repositório. |
| Script do Inno Setup | Definir versão, arquivos de origem, destino por usuário, atalhos e desinstalação. Deve estar versionado no repositório e consumir a mesma pasta usada no ZIP. |

Exemplo do comando que deverá ser disponibilizado quando os scripts forem implementados:

```powershell
.\scripts\deploy.ps1 -Version 0.1.0
```

Neste projeto, “deploy” significa preparar os arquivos locais para distribuição. O script não deve publicar releases, enviar arquivos a serviços externos nem instalar a aplicação automaticamente no computador de desenvolvimento. A validação em ambiente limpo é uma etapa posterior à geração dos artefatos e deve ter seus resultados registrados.

A preparação do ambiente de build pode exigir rede para obter ferramentas e dependências; a instalação e a execução dos artefatos finais devem funcionar offline. As versões de PyInstaller e Inno Setup devem ser fixadas ao preparar e validar a cadeia de build. Assinatura de código e atualização automática ficam fora do escopo da versão inicial.

Referências das ferramentas selecionadas: [PyInstaller](https://pyinstaller.org/en/stable/), [compilador de linha de comando do Inno Setup](https://jrsoftware.org/inno-setup/documentation/topic_compilercmdline.htm) e [configuração de privilégios do instalador](https://jrsoftware.org/inno-setup/documentation/topic_setup_privilegesrequired.htm).

## 8. Condições de conclusão da versão inicial

A versão inicial estará pronta para entrega quando:

1. As validações técnicas pendentes descritas na seção 9 estiverem concluídas e suas decisões e limitações registradas.
2. Os critérios de aceite dos requisitos funcionais e as verificações não funcionais estiverem atendidos no ambiente de referência.
3. Os testes automatizados passarem e as verificações manuais tiverem seus resultados e limitações registrados.
4. A documentação do código puder ser gerada e o README contiver os procedimentos descritos em RD-02.
5. Os scripts de build e deploy gerarem o ZIP, o instalador e seus checksums, respeitando as versões fixadas e interrompendo diante de falhas.
6. O pacote portátil e o instalador tiverem sido validados em Windows 11 x64 sem Python instalado, incluindo instalação por usuário, atalhos e desinstalação, com compatibilidade e limitações documentadas.

## 9. Pontos em aberto e recomendações

Os pontos de escopo discutidos nesta revisão estão decididos. Permanecem as atividades de validação já previstas: protótipo do desenho e da moldura nativa, compatibilidade e fixação das versões das ferramentas de build, validação do ZIP e do instalador e medição de recursos. Essas atividades não reabrem as decisões de produto; devem confirmar a viabilidade e registrar eventuais limitações antes da entrega.

## 10. Síntese da revisão dos requisitos

A especificação original estabelecia uma direção clara, mas misturava funcionalidades, escolhas técnicas e possibilidades futuras. Esta revisão acrescenta identificadores, critérios verificáveis, convenções matemáticas e tratamento de situações que poderiam causar divergências na implementação: mudança de hora, retomada, atraso de atualização, escalas de tela e alternância de topo.

A plataforma da versão inicial está definida como Windows 11 x64; a validação do pacote nesse ambiente ainda deve ser executada. Os tamanhos inicial e mínimo e a aparência baseada no SVG estão definidos em RF-01 e RF-05, com validação visual ainda a executar. Moldura automática, transparência em repouso, menu de contexto com acesso por teclado e ausência de persistência estão definidos em RF-06 a RF-08 e na seção 5. A alternância da moldura nativa e a transparência dependem da validação técnica do protótipo. O orçamento de recursos está definido em RNF-08 a RNF-10 e deve ser verificado no pacote distribuído pelo procedimento da seção 4.

O empacotamento está definido com PyInstaller em modo `onedir`, ZIP portátil e instalador por usuário com Inno Setup, gerados por scripts PowerShell conforme RD-01 a RD-07. A geração dos artefatos e a validação da instalação e execução ainda devem ser implementadas e executadas.
