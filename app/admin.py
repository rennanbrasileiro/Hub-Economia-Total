"""Explicit local administrator provisioning; never called on web startup."""
from getpass import getpass

from pydantic import EmailStr, TypeAdapter
from sqlmodel import SQLModel, Session, select

from app.main import AccessToken, Role, User, engine
from app.passwords import hash_password


def provision_admin(session, email: str, password: str) -> None:
    if not 16 <= len(password) <= 200:
        raise ValueError('Use uma senha de 16 a 200 caracteres.')
    user = session.exec(select(User).where(User.email == email)).first()
    if user and user.role != Role.ADMIN:
        raise ValueError('Conta comum existente; não será promovida.')
    if user:
        user.password_hash = hash_password(password)
        for token in session.exec(select(AccessToken).where(AccessToken.user_id == user.id)).all():
            session.delete(token)
    else:
        user = User(email=email, password_hash=hash_password(password), role=Role.ADMIN)
    session.add(user)
    session.commit()


def main():
    email = str(TypeAdapter(EmailStr).validate_python(input('Email do administrador: ').strip()))
    password = getpass('Nova senha: ')
    if password != getpass('Repita a senha: '):
        raise SystemExit('Senhas diferentes; nada alterado.')
    if input('Digite CONFIRMAR para criar/redefinir administrador e revogar suas sessões: ') != 'CONFIRMAR':
        raise SystemExit('Cancelado; nada alterado.')
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        provision_admin(session, email, password)
    print('Administrador provisionado; sessões anteriores revogadas.')


if __name__ == '__main__':
    main()
