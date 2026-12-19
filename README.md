# Comunicação sem fio para IoT com a BitDogLab

Três práticas da capacitação EmbarcaTech com Raspberry Pi Pico W, firmware em C e aplicações em Python. A primeira transforma a placa em servidor web. A segunda envia a posição do joystick ao computador. A terceira reúne joystick, botões, temperatura e umidade em um painel web.

[Relatório da atividade em PDF](Tarefa_Pratica_IOT_2_Tiago%20Lauriano%20Copelli.pdf) · [Painel HTML](Aplicacoes%20IoT/Enunciado_3/dashboard.html) · [Teste sem placa](Aplicacoes%20IoT/Enunciado_3/teste_ponte.py)

| Prática | Caminho dos dados | Intervalo nominal |
| --- | --- | --- |
| [1 · Botão e DHT11](Aplicacoes%20IoT/Enunciado_1/aplicacoesIoT/) | Navegador → Pico W por HTTP na porta TCP 8081 | O navegador recarrega a página a cada segundo |
| [2 · Rosa dos ventos](Aplicacoes%20IoT/Enunciado_2/RosaDosVentos/rosaDosVentos/) | Pico W → Python por UDP na porta 8081 | 100 ms entre envios |
| [3 · Painel web](Aplicacoes%20IoT/Enunciado_3/) | Pico W → Python por TCP 8082 → navegador por WebSocket 8083 | 2 s entre amostras |

## Teste sem placa

Com Python 3.12, abra um terminal na raiz do repositório e execute os comandos abaixo. O teste inicia serviços temporários na interface local e simula o envio da Pico W.

```bash
cd "Aplicacoes IoT/Enunciado_3"
python -m pip install websockets==16.0
python teste_ponte.py
```

O resultado esperado é `Teste TCP → WebSocket aprovado.` O teste verifica a saudação da placa, envia uma linha incompleta e confere se o próximo pacote chega ao cliente WebSocket com os campos e tipos esperados.

## Preparação da placa

| Sinal | Prática 1 | Prática 2 | Prática 3 |
| --- | --- | --- | --- |
| Botão A | GP5 | — | GP5 |
| Botão B | — | — | GP6 |
| Joystick X e Y | — | GP27 e GP26 | GP27 e GP26 |
| Botão do joystick | — | GP22, sem envio | GP22 |
| Dados do DHT11 | **GP8** | — | **GP16** |

Cada prática tem seu próprio `CMakeLists.txt`. Os projetos usam a placa `pico_w` e indicam Pico SDK 2.1.1. Prepare o SDK com seus submódulos, a ferramenta de compilação Arm e o CMake. Configure `PICO_SDK_PATH` para a pasta do SDK.

1. Abra a pasta que contém o arquivo C da prática escolhida.
2. Copie `wifi_local.exemplo.h` para `wifi_local.h` na mesma pasta. Informe a rede e a senha somente na cópia local. Nas práticas 2 e 3, substitua o endereço de exemplo pelo IPv4 do computador que executa o servidor.
3. Compile nessa pasta com os comandos abaixo.
4. Conecte a Pico W em modo BOOTSEL e copie o arquivo `.uf2` gerado em `build-local` para a unidade da placa.

```bash
cmake -S . -B build-local -DPICO_BOARD=pico_w
cmake --build build-local
```

O Git ignora a configuração local e os binários UF2, pois a compilação incorpora os dados da rede ao firmware.

## 1 · Servidor HTTP na placa

O [firmware](Aplicacoes%20IoT/Enunciado_1/aplicacoesIoT/aplicacoesIoT.c) lê o botão A e o DHT11 ao receber uma requisição HTTP. Com a placa na mesma rede do computador, identifique seu endereço na lista de dispositivos do roteador ou hotspot e abra `http://IP_DA_PLACA:8081/`. Pressione o botão e aguarde a próxima atualização da página.

## 2 · Joystick e rosa dos ventos

Na [pasta da prática 2](Aplicacoes%20IoT/Enunciado_2/RosaDosVentos/rosaDosVentos/), instale as dependências e execute o programa no próprio diretório para que ele encontre a imagem `ROSA DOS VENTOS.jpg`.

```bash
python -m pip install numpy matplotlib
python server.py
```

A placa envia apenas os dois eixos, por exemplo `VRX=3548 VRY=2048`. O Python calcula a direção em relação ao centro (2048, 2048) e divide o círculo em oito setores. Esse exemplo corresponde a leste. Para inspecionar os datagramas em texto, feche a janela do servidor gráfico e execute `python teste.py`. Os dois programas usam a mesma porta UDP.

## 3 · Painel web de telemetria

```mermaid
flowchart LR
    A["Pico W"] -->|"TCP 8082 · uma linha por amostra"| B["servidor.py"]
    B -->|"WebSocket 8083 · JSON"| C["dashboard.html"]
```

O desafio original propunha um servidor na nuvem. Para reproduzir a comunicação em bancada, use uma rede local de teste. O servidor aceita conexões apenas do próprio computador por padrão. Para receber da placa, use o mesmo IPv4 em `IP_SERVIDOR` no firmware e em `IOT_HOST` no computador.

No PowerShell, dentro de [Enunciado_3](Aplicacoes%20IoT/Enunciado_3/), substitua o IP de exemplo pelo do computador e inicie o servidor com a dependência instalada no teste inicial.

```powershell
$env:IOT_HOST = "192.168.1.50"
python servidor.py
```

Em outro terminal, na mesma pasta, inicie o servidor de arquivos com o mesmo endereço.

```bash
python -m http.server 8000 --bind 192.168.1.50
```

Abra `http://192.168.1.50:8000/dashboard.html` usando o IP escolhido. O painel usa o endereço da página para abrir o WebSocket e carrega Chart.js de uma CDN. A porta 8000 serve a página, enquanto 8082 e 8083 transportam a telemetria. Mantenha os serviços na rede de teste, pois o exemplo usa TCP e WebSocket sem autenticação.

O [firmware da prática 3](Aplicacoes%20IoT/Enunciado_3/rosaDosVentosWEB/rosaDosVentosWEB.c) termina cada amostra com uma quebra de linha.

```text
VRX=3072 VRY=2048 BTN=1 A=0 B=1 TEMP=24.5 UMI=60.0
```

Os três botões usam 1 para pressionado e 0 para solto. O [servidor](Aplicacoes%20IoT/Enunciado_3/servidor.py) converte os eixos em inteiros e mantém os outros campos como texto. Se o DHT11 falhar, o firmware reutiliza os valores anteriores. Uma leitura repetida pode indicar falha de aquisição.

## Documentação e autoria

O relatório registra a atividade original. A edição pública preserva o texto das 67 páginas, com dados de rede ocultados e imagens omitidas. Para compilar e executar a versão atual, siga este README.

[Tiago Lauriano Copelli](https://github.com/tiagocopelli) · EmbarcaTech
