path = 'crpi_v38/outputs/final_submission/dashboard/dashboard_data.js'
with open(path, 'a', encoding='utf-8') as f:
    f.write('\nif (typeof window !== "undefined") window.CRPI_DATA = CRPI_DATA;\nif (typeof module !== "undefined") module.exports = CRPI_DATA;\n')
print('Appended window binding successfully')
