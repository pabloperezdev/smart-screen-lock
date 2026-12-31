# Smart Screen Lock

Proof of concept em Python para proteger uma estação Windows quando o usuário se afasta: a webcam detecta **presença**, um temporizador confirma a ausência e a aplicação solicita o **bloqueio nativo do Windows**.

> A câmera não autentica ninguém. Ela não substitui senha, PIN ou Windows Hello, não desbloqueia a sessão e não captura credenciais.

## Demo segura (sem câmera, sem bloquear)

```bash
python -m pip install -e .[dev]
python -m smart_screen_lock.cli --simulate
pytest -q
```

A simulação usa um detector determinístico e um serviço de bloqueio mock. Nenhuma máquina é bloqueada.

## Como funciona

```mermaid
stateDiagram-v2
    [*] --> Monitoring
    Monitoring --> AbsenceDetected: ausência confirmada
    AbsenceDetected --> Monitoring: retorno antes do limite
    AbsenceDetected --> Locking: timeout atingido
    Locking --> Locked: bloqueio nativo solicitado
    Locked --> Monitoring: sessão retomada após autenticação Windows
    Monitoring --> CameraError: falha da câmera
    CameraError --> Monitoring: câmera recuperada
```

Componentes:

- `PresenceDetector`: presença local via OpenCV, atrás de uma interface testável.
- `ApplicationController`: confirmações consecutivas, temporizador e regra de bloqueio único.
- `StateManager`: transições explícitas e inválidas rejeitadas.
- `WindowsLockService`: chama `LockWorkStation`; o padrão é `MockLockService`.
- `AuditLogger`: eventos JSONL sem imagens, senhas ou dados biométricos.
- `AppConfig`: parâmetros validados; bloqueio nativo desligado por padrão.

## Uso com webcam

```bash
python -m pip install -e .[camera]
python -m smart_screen_lock.cli --camera
```

Isso apenas monitora presença e usa o mock de bloqueio. Para solicitar o bloqueio nativo no Windows, a ativação é explícita:

```powershell
python -m smart_screen_lock.cli --camera --enable-native-lock
```

Teste primeiro em ambiente controlado. Políticas corporativas, EDR/GPO, drivers e o comportamento da câmera durante a tela bloqueada precisam de validação no hardware alvo.

## Privacidade e LGPD

- Processamento local; nenhum frame é armazenado ou transmitido.
- V1 detecta presença, **não identifica** a pessoa e não cria template biométrico.
- Logs registram eventos operacionais, sem imagem e sem credencial.
- Falha de câmera nunca desbloqueia a sessão.
- Uso corporativo exige avaliação de finalidade, necessidade, transparência, retenção de logs e aprovação de Segurança/Privacidade.
- Reconhecimento facial é evolução separada, fora desta V1.

## Configuração

Veja [`config.example.json`](config.example.json). Valores inválidos falham na inicialização em vez de desativar proteções silenciosamente.

## Roadmap

1. Medir falsos bloqueios, iluminação, óculos, obstrução e consumo de CPU/memória.
2. Validar recuperação e estado real da sessão no Windows.
3. Empacotar para piloto controlado.
4. Avaliar identidade apenas com justificativa, anti-spoofing e governança formal.

## Licença

MIT.
