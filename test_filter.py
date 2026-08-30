import json

with open("config/OAI_CONFIG_LIST", "r") as f:
    all_configs = json.load(f)

config_list_primary = [c for c in all_configs if "primary" in c.get("tags", [])]
config_list_fallback = [c for c in all_configs if "fallback" in c.get("tags", [])]

print("Modèle principal:", config_list_primary[0]["model"])
print("Modèle fallback:", config_list_fallback[0]["model"])
