from sqlalchemy.orm import Session
from app.core.security import hash_password
from app.models import Role, User, RefreshToken, AuditLog


def get_or_create_role(db: Session, name: str) -> Role:
    role = db.query(Role).filter(Role.name == name).first()
    if role:
        return role
    role = Role(name=name)
    db.add(role)
    db.commit()
    db.refresh(role)
    return role


def create_user(db: Session, email: str, full_name: str, password: str, role_name: str) -> User:
    role = get_or_create_role(db, role_name)
    user = User(
        email=email,
        full_name=full_name,
        hashed_password=hash_password(password),
        role=role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def create_refresh_token(db: Session, jti: str, user: User) -> RefreshToken:
    token = RefreshToken(jti=jti, user=user)
    db.add(token)
    db.commit()
    db.refresh(token)
    return token


def revoke_refresh_token(db: Session, token: RefreshToken) -> None:
    token.revoked = True
    db.add(token)
    db.commit()


def add_audit_log(db: Session, actor_id: int, action: str, entity_type: str, entity_id: str, metadata: str = ""):
    log = AuditLog(
        actor_id=actor_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        metadata=metadata,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log
