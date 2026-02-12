from app import app

print("🔍 Listando todas as rotas disponíveis:")
print("-" * 50)

for rule in app.url_map.iter_rules():
    print(f"Endpoint: {rule.endpoint}")
    print(f"  Rota: {rule.rule}")
    print(f"  Métodos: {', '.join(rule.methods)}")
    print("-" * 30)

print("\n📋 Endpoints disponíveis:")
for endpoint in app.view_functions:
    print(f"  - {endpoint}")