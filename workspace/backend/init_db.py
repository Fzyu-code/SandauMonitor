from app.core.database import SessionLocal, engine, Base
from app.models.user import User
from app.models.knowledge import KnowledgeBase
from app.models.alert import Alert
from app.models.device import DeviceManagement
from app.core.security import get_password_hash
from sqlalchemy import func


def init_db():
    print("创建数据库表...")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            admin = User(
                username="admin",
                password=get_password_hash("admin123"),
                role="admin"
            )
            db.add(admin)
            db.commit()
            print("管理员账户已创建: admin / admin123")
        else:
            print("管理员账户已存在")

    except Exception as e:
        print(f"初始化失败: {e}")
        db.rollback()
    finally:
        db.close()

    print("数据库初始化完成!")


if __name__ == "__main__":
    init_db()
