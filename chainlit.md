# Bienvenue sur WikiSearch

Posez une question et consultez une réponse construite avec un modèle local
et des informations issues de Wikipédia.

## Comment cela fonctionne

1. Votre question est envoyée à l'agent LangGraph.
2. Si nécessaire, celui-ci recherche des articles pertinents.
3. Les titres sont comparés sémantiquement avec Qdrant.
4. Le contenu Wikipédia correspondant est utilisé comme contexte.
5. Le modèle Ollama sélectionné rédige la réponse.

## Modèles disponibles

Vous pouvez sélectionner un modèle dans les paramètres du chat :

- `qwen3.5:4b`
- `llama3.2:3b`
- `lfm3:1.7b`

Le modèle doit être installé localement dans Ollama avant son utilisation.

## Avant de commencer

- Vérifiez que Ollama est lancé.
- Vérifiez que le modèle choisi est disponible.
- Vérifiez que Qdrant est accessible sur `http://localhost:6333`.
- Lancez l'API FastAPI sur `http://localhost:8000`.

## À propos des réponses

WikiSearch limite ses recherches aux articles Wikipédia disponibles. Les
réponses peuvent néanmoins contenir des erreurs : vérifiez les informations
importantes et les sources citées avant une utilisation critique.
