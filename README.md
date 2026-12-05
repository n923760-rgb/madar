# MADAR — مدار

«بس أرسلها لمدار.»

MADAR is an Arabic-first personal intelligence app for iOS and Android. Its
native foundation uses Flutter, FastAPI and PostgreSQL. The app keeps the central
MADAR circle, four physical shortcuts and an explicit capture alternative.

- [Product Master v3.0](docs/product/MADAR_MASTER_v3.0.md)
- [Native architecture](docs/architecture/NATIVE_ARCHITECTURE_v3.0.md) and [native UX](docs/ux/NATIVE_UX_v3.0.md)
- [Flutter foundation](apps/mobile/README.md) and [API foundation](apps/api/README.md)
- [Native UX browser simulation](docs/ux/native-preview-v3/README.md)
- [Master Roadmap](ENGINEERING/MASTER_ROADMAP.md) and [documentation index](docs/README.md)

The mobile client currently uses synthetic fixtures. The API can persist source
and confirmed actions in a development database. API identity is fail-closed,
and the mobile client has no live service connection. Use synthetic data only.
