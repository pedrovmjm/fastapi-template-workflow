# Princípios de engenharia

Valem para planejar, implementar e revisar. Cada um tem o que fazer e quando não se aplica.

## 1. Objetivo antes da solução

Reescreva o pedido em uma frase com o resultado esperado e a menor mudança que o entrega. Se o usuário
pediu um meio ("coloque Redis"), registre o fim ("a listagem responder rápido") e confira se o meio é
o caminho mais curto. Se ele insistir no meio, faça o meio: a decisão é dele.

## 2. Causa raiz

1. Reproduza. Sem reprodução, não há como saber se corrigiu.
2. Siga até o primeiro ponto em que o sistema fez o que não devia.
3. Corrija lá. Um `if` no chamador só vale quando o estado ruim é legítimo.
4. Procure o mesmo defeito nos outros consumidores e corrija todos na mesma mudança.

Exemplo: a página 1 começa no 11º item. Ajustar a rota esconde o erro; o recorte de páginas é usado
também por faturas, e é nele que a correção vai.

## 3. Duas tentativas, depois ataque a premissa

Se duas correções apoiadas na mesma suposição falharam, pare de tentar variações. Escreva a suposição
e teste-a diretamente: imprima o valor, rode isolado, leia a versão instalada da biblioteca.

## 4. Apagar antes de acrescentar

Pergunte primeiro o que pode sair. Não crie abstração com um único chamador, camada que só repassa nem
opção que ninguém usa. Migrou os chamadores? Apague o caminho antigo na mesma entrega.

## 5. Formato do dado primeiro

Em código novo, defina entradas, saídas e quem é dono de cada estado antes da lógica. Estado com dois
donos vira bug de sincronização. Prefira tipos que tornem o estado inválido impossível.

## 6. Fronteiras

Valide o que entra no sistema: requisição, resposta de provedor, arquivo, variável de ambiente. Do
lado de dentro, confie nos tipos. Validação repetida em toda camada esconde onde a regra mora.

## 7. Provar

| Não é prova | É prova |
|---|---|
| Compilou | Teste que falhava e agora passa |
| Li o código e parece certo | Saída do comando executado |
| O subagente disse que rodou | O retorno que você conferiu |

Sem como executar, diga "não executado" e por quê. Nunca apresente leitura como verificação.

## 8. Regra repetida vira controle

Na segunda vez que a mesma correção aparecer, prefira, nesta ordem: tipo, teste, lint, hook, script e
só então texto. Ver [aprender com correções](learning-from-corrections.md).

## 9. Não bloquear no que é reversível

Escolha reversível: decida, diga o que escolheu e siga. Ação destrutiva, publicação, dado de terceiro
ou mudança de contrato: pergunte antes.

## 10. Testes não se enfraquecem

Teste falhando é informação. Só mude a asserção quando o comportamento esperado mudou por decisão, e
registre a decisão.
