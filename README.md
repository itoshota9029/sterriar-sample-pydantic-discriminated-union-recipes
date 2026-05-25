# Pydantic v2 Discriminated Union 実戦集

[![CI](https://github.com/itoshota9029/sterriar-sample-pydantic-discriminated-union-recipes/actions/workflows/ci.yml/badge.svg)](https://github.com/itoshota9029/sterriar-sample-pydantic-discriminated-union-recipes/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)

Pydantic v2 で discriminated union を使った実用パターンと、よく遭遇する失敗の対処を集めたサンプルリポジトリです。

## 🎯 概要

このリポジトリでは、以下のような実用的な discriminated union パターンを紹介します：

- **イベントシステム**: 異なる種類のイベント（ユーザー登録、ログイン、購入など）を型安全に扱う
- **通知システム**: メール、SMS、プッシュ通知などを統一的に処理
- **支払い方法**: クレジットカード、銀行振込、電子マネーなどの多様な決済手段

## 📦 インストール

```bash
git clone https://github.com/itoshota9029/sterriar-sample-pydantic-discriminated-union-recipes.git
cd sterriar-sample-pydantic-discriminated-union-recipes
pip install -e ".[dev]"
```

## 🚀 使い方

### イベントシステムの例

```python
from src.events import Event, UserRegisteredEvent, UserLoginEvent
import json

# JSON からイベントを復元
event_data = {
    "type": "user_registered",
    "user_id": "u123",
    "email": "user@example.com",
    "registration_source": "web"
}

event = Event.model_validate(event_data)
print(f"Event type: {event.type}")

if isinstance(event, UserRegisteredEvent):
    print(f"New user: {event.email}")
```

### 通知システムの例

```python
from src.notifications import Notification, EmailNotification, SmsNotification

notifications = [
    EmailNotification(
        type="email",
        recipient="user@example.com",
        subject="Welcome!",
        body="Thank you for joining."
    ),
    SmsNotification(
        type="sms",
        phone_number="+819012345678",
        message="Your code is 123456"
    ),
]

for notification in notifications:
    # discriminator により適切な型が自動選択される
    print(f"Sending {notification.type} to {notification.get_destination()}")
```

## 🧪 テスト

```bash
# すべてのテストを実行
pytest

# カバレッジ付き
pytest --cov=src --cov-report=html
```

## 🔍 コード品質チェック

```bash
# Linting
ruff check

# Formatting check
ruff format --check

# Format code
ruff format
```

## 📚 主な機能

### Discriminated Union とは

Pydantic v2 の discriminated union は、複数の型を持つフィールドを効率的かつ型安全に処理する機能です。
`discriminator` パラメータを使用することで：

1. **パフォーマンス向上**: 最初にdiscriminator フィールドを確認し、適切な型のみを検証
2. **明確なエラーメッセージ**: どの型にもマッチしない場合、分かりやすいエラーが返される
3. **型安全性**: タグベースで型を絞り込むことで、IDE のサポートが向上

### よくある失敗と対処法

このリポジトリには、以下のような実際の開発でよくある問題への対処例も含まれています：

- discriminator フィールドの命名規則
- デフォルト値の扱い方
- ネストした discriminated union
- JSON シリアライゼーション/デシリアライゼーション

## 📄 ライセンス

MIT License

## 🤝 コントリビューション

Issue や Pull Request を歓迎します！
