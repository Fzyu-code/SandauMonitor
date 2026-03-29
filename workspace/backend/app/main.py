from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import auth, users, knowledge, alerts, devices
from app.core.database import Base, engine, SessionLocal
from app.core.security import get_password_hash
from app.models.user import User
from app.tasks.alert_pull import pull_alerts
from apscheduler.schedulers.background import BackgroundScheduler
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

Base.metadata.create_all(bind=engine)


def init_db():
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            admin_user = User(
                username="admin",
                password=get_password_hash("admin123"),
                role="admin"
            )
            db.add(admin_user)
            db.commit()
            logger.info("已创建默认管理员账号: admin / admin123")
    finally:
        db.close()


init_db()

app = FastAPI(title="智能网络监控平台 API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/v1")
app.include_router(users.router, prefix="/api/v1")
app.include_router(knowledge.router, prefix="/api/v1")
app.include_router(alerts.router, prefix="/api/v1")
app.include_router(devices.router, prefix="/api/v1")


@app.get("/")
def root():
    return {"message": "智能网络监控平台 API", "version": "1.0.0"}


@app.get("/health")
def health():
    return {"status": "ok"}


scheduler = BackgroundScheduler()
scheduler.add_job(pull_alerts, 'interval', seconds=30)
scheduler.start()

logger.info("定时任务已启动，每30秒拉取一次告警")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
