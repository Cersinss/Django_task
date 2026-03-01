CREATE TABLE "shop_category" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(255) NOT NULL UNIQUE);

CREATE TABLE "shop_manufacturer" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(255) NOT NULL UNIQUE);

CREATE TABLE "shop_order" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "number" integer unsigned NOT NULL UNIQUE CHECK ("number" >= 0), "order_date" date NOT NULL, "delivery_date" date NOT NULL, "client_name" varchar(255) NOT NULL, "code" integer unsigned NOT NULL CHECK ("code" >= 0), "status" varchar(100) NOT NULL, "user_id" bigint NULL REFERENCES "shop_user" ("id") DEFERRABLE INITIALLY DEFERRED, "pickup_point_id" bigint NOT NULL REFERENCES "shop_pickuppoint" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "shop_orderitem" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "quantity" integer unsigned NOT NULL CHECK ("quantity" >= 0), "order_id" bigint NOT NULL REFERENCES "shop_order" ("id") DEFERRABLE INITIALLY DEFERRED, "product_id" bigint NOT NULL REFERENCES "shop_product" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "shop_pickuppoint" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "address" varchar(500) NOT NULL);

CREATE TABLE "shop_product" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "article" varchar(50) NOT NULL UNIQUE, "name" varchar(255) NOT NULL, "description" text NOT NULL, "price" decimal NOT NULL, "unit" varchar(50) NOT NULL, "quantity" integer unsigned NOT NULL CHECK ("quantity" >= 0), "discount" smallint unsigned NOT NULL CHECK ("discount" >= 0), "photo" varchar(255) NOT NULL, "category_id" bigint NOT NULL REFERENCES "shop_category" ("id") DEFERRABLE INITIALLY DEFERRED, "manufacturer_id" bigint NOT NULL REFERENCES "shop_manufacturer" ("id") DEFERRABLE INITIALLY DEFERRED, "supplier_id" bigint NOT NULL REFERENCES "shop_supplier" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "shop_supplier" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(255) NOT NULL UNIQUE);

CREATE TABLE "shop_user" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "password" varchar(128) NOT NULL, "last_login" datetime NULL, "is_superuser" bool NOT NULL, "first_name" varchar(150) NOT NULL, "last_name" varchar(150) NOT NULL, "is_staff" bool NOT NULL, "is_active" bool NOT NULL, "date_joined" datetime NOT NULL, "email" varchar(254) NOT NULL UNIQUE, "full_name" varchar(255) NOT NULL, "role" varchar(20) NOT NULL);

CREATE TABLE "shop_user_groups" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "user_id" bigint NOT NULL REFERENCES "shop_user" ("id") DEFERRABLE INITIALLY DEFERRED, "group_id" integer NOT NULL REFERENCES "auth_group" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "shop_user_user_permissions" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "user_id" bigint NOT NULL REFERENCES "shop_user" ("id") DEFERRABLE INITIALLY DEFERRED, "permission_id" integer NOT NULL REFERENCES "auth_permission" ("id") DEFERRABLE INITIALLY DEFERRED);
