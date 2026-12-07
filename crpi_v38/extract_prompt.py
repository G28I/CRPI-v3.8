import json

with open(r'C:\Users\ramak\.gemini\antigravity\brain\6b007354-6f8c-4fab-aedf-6761428b6bbb\.system_generated\logs\transcript_full.jsonl', 'r', encoding='utf-8') as f:
    for line in f:
        data = json.loads(line)
        if data.get('step_index') == 2579:
            with open('crpi_v38/phase_6_2_1_prompt.txt', 'w', encoding='utf-8') as out:
                out.write(data['content'])
            print("Extracted prompt successfully!")
            break
