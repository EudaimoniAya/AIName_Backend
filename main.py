from fastapi_mail import FastMail, MessageSchema, MessageType

from dependencies import get_mail
from settings import settings
from fastapi import FastAPI
from fastapi import Depends
from aiosmtplib import SMTPResponseException
from routers.auth_router import router as auth_router
from routers.name_router import router as name_router
from routers.auth_test_router import router as auth_test_router
import uvicorn

app = FastAPI()

app.include_router(auth_router)
app.include_router(name_router)
# app.include_router(auth_test_router)

@app.get("/")
async def root():
    return {"Hello": "World"}


@app.get("/mail/test")
async def mail_test(
        email: str,
        mail: FastMail = Depends(get_mail)
):
    message = MessageSchema(
        subject="Hello",
        recipients=[email],
        body="Hello, {}!".format(email),
        subtype=MessageType.plain,
    )
    try:
        await mail.send_message(message)
    except SMTPResponseException as e:
        if e.code == -1 and b"\\x00\\x00\\x00" in str(e).encode():
            print("⚠ 忽略 QQ 邮箱 SMTP 关闭阶段的非标准响应（邮件已成功发送）")
    # 会出现500错误 这是FastMail的一个bug，
    # 可能QQ邮箱没有返回标注的数据格式，而FastMail并未处理好这些非标准数据
    return {"message": "Email sent!"}


if __name__ == '__main__':
    # print("MySQL连接字符串: ", settings.main_database_url)
    # print("PostgreSQL连接字符串: ", settings.session_database_url)
    uvicorn.run("main:app", port=8080, reload=True)
