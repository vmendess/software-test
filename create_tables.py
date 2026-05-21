from ecommerce.database import Base, engine

# IMPORTANTE:
# força carregamento dos modelos ORM
from ecommerce import models

# cria todas as tabelas
Base.metadata.create_all(bind=engine)

print("Tabelas criadas com sucesso!")