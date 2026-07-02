"""MongoDB Atlas connection via motor async driver."""

from motor.motor_asyncio import AsyncIOMotorClient
from config import get_settings
import certifi

settings = get_settings()

client: AsyncIOMotorClient = None
db = None


async def connect_db():
    """Connect to MongoDB Atlas."""
    global client, db
    client = AsyncIOMotorClient(settings.MONGODB_URL, tlsCAFile=certifi.where())
    db = client[settings.DB_NAME]
    # Verify connection
    try:
        await client.admin.command("ping")
        print(f"Connected to MongoDB Atlas — database: {settings.DB_NAME}")
    except Exception as e:
        print(f"MongoDB connection failed: {e}")
        raise


async def close_db():
    """Close MongoDB connection."""
    global client
    if client:
        client.close()
        print("🔌 MongoDB connection closed")


def get_db():
    """Return the database instance."""
    return db


# Collection accessors
def syllabi_collection():
    return db["syllabi"]


def plans_collection():
    return db["plans"]


def progress_collection():
    return db["progress"]


def quizzes_collection():
    return db["quizzes"]


def users_collection():
    return db["users"]


def documents_collection():
    return db["documents"]
