from core.database import engine
import asyncio

async def test_connection():
    async with engine.connect() as conn:
        print("✅ 数据库连接成功!")
        # 可以执行一个简单查询验证
        result = await conn.execute("SELECT *")
        print(f"测试查询结果: {result.fetchone()}")

if __name__ == '__main__':
    asyncio.run(test_connection())