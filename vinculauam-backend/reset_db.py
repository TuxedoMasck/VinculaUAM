import asyncio
from database import engine, Base
import models

async def reset():
    print("Conectando a Ubuntu Server...")
    async with engine.begin() as conn:
        print("Destruyendo tablas antiguas...")
        await conn.run_sync(Base.metadata.drop_all)
        
        print("Creando tablas nuevas con la estructura actualizada...")
        await conn.run_sync(Base.metadata.create_all)
        
    print("¡Listo! Base de datos reiniciada con éxito.")

if __name__ == "__main__":
    asyncio.run(reset())