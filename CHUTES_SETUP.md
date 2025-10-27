# Configuration Chutes.ai pour le Trading Agent

## Problème
L'erreur `Error code: 404 - {'detail': 'No matching chute found!'}` signifie que :
1. Les modèles spécifiés ne sont pas disponibles sur votre compte Chutes.ai
2. OU l'API key n'est pas valide
3. OU le endpoint est incorrect

## Solution

### 1. Obtenir une Chutes.ai API Key
- Allez sur https://app.chutes.ai
- Créez un compte / Connectez-vous
- Navigez vers Settings → API Keys
- Créez une nouvelle clé (copie-la, tu ne pourras pas la revoir!)

### 2. Configurer l'environnement
```bash
# Ajoute à ton .env ou .bashrc
export CHUTES_API_KEY="your-actual-api-key-here"
export CHUTES_BASE_URL="https://llm.chutes.ai"
```

### 3. Vérifier quels modèles sont disponibles
```bash
curl -X GET "https://llm.chutes.ai/v1/models" \
  -H "Authorization: Bearer YOUR_API_KEY"
```

### 4. Les modèles configurés par défaut
Le système tente d'utiliser ces modèles :
- **Quick Think**: `meituan-longcat/LongCat-Flash-Chat-FP8`
- **Deep Think**: `deepseek-ai/DeepSeek-R1-0528-Qwen3-8B`

⚠️ **IMPORTANT**: Ces modèles doivent être disponibles sur ton compte Chutes.ai!

### 5. Remplacer les modèles par défaut
Si ces modèles n'existent pas, édite `config/llm_providers.yaml` :

```yaml
# Trouver la section chutes et remplacer les modèles
providers:
  chutes:
    models:
      quick_think:
        - "YOUR-ACTUAL-MODEL-ID"  # Remplace avec ton modèle réel
      deep_think:
        - "YOUR-ACTUAL-DEEP-MODEL-ID"  # Remplace avec ton modèle réel
```

### 6. Tester la configuration
```bash
python -c "
import os
import requests

api_key = os.getenv('CHUTES_API_KEY')
if not api_key:
    print('❌ CHUTES_API_KEY not configured')
else:
    # Test une requête simple
    response = requests.post(
        'https://llm.chutes.ai/v1/chat/completions',
        headers={
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        },
        json={
            'model': 'YOUR-MODEL-ID',
            'messages': [{'role': 'user', 'content': 'Hello'}],
            'max_tokens': 10
        }
    )
    print(f'Status: {response.status_code}')
    if response.status_code != 200:
        print(f'Error: {response.json()}')
    else:
        print('✅ Configuration works!')
"
```

## Si tu utilises OpenAI à la place
Si Chutes.ai ne fonctionne pas, tu peux revenir à OpenAI :

```yaml
# config/llm_providers.yaml
default_provider: "openai"  # Change "chutes" à "openai"
default_models:
  quick_think: "openai:gpt-4o-mini"
  deep_think: "openai:o3-mini"
```

Puis make sure ton API key OpenAI est configurée:
```bash
export OPENAI_API_KEY="sk-..."
```

## Troubleshooting

| Erreur | Cause | Solution |
|--------|-------|----------|
| `No matching chute found!` | Modèle n'existe pas | Vérifier API key, vérifier modèles disponibles |
| `401 Unauthorized` | API key invalide | Vérifier CHUTES_API_KEY |
| `Connection refused` | Endpoint incorrect | Vérifier CHUTES_BASE_URL |
| `Invalid model ID` | Format de modèle incorrect | Vérifier le format exact du modèle |

