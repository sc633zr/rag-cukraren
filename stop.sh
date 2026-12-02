#!/bin/bash
# Zastaví aplikáciu a Ollamu spustené z tohto priečinka (iné programy ostanú bežať).
cd "$(dirname "$0")"

# aplikácia = proces server.py, ktorý beží v tomto priečinku
for pid in $(pgrep -f "server\.py"); do
    if [ "$(lsof -a -p "$pid" -d cwd -Fn | sed -n 's/^n//p')" = "$PWD" ]; then
        kill "$pid" && echo "Aplikácia zastavená."
    fi
done
sleep 3

# poistka, ak Ollama alebo modely ostali bežať
pkill -f "$PWD/tools/ollama/ollama serve" && echo "Ollama zastavená."
pkill -f "$PWD/tools/ollama/llama-server" && echo "Modely uvoľnené z pamäte."
exit 0
