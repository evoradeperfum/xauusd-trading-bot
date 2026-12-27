import {
  boolean,
  index,
  integer,
  jsonb,
  numeric,
  pgEnum,
  pgTable,
  text,
  timestamp,
  uniqueIndex,
} from "drizzle-orm/pg-core";

/**
 * Control-plane schema (deployment-architecture/06).
 * No broker passwords or plaintext credentials are stored anywhere.
 * Credential envelopes (ciphertext only) arrive in Stage 5.
 */

// --- Better Auth tables ---------------------------------------------------
export const user = pgTable("user", {
  id: text("id").primaryKey(),
  name: text("name").notNull(),
  email: text("email").notNull().unique(),
  emailVerified: boolean("email_verified").notNull().default(false),
  image: text("image"),
  createdAt: timestamp("created_at").notNull().defaultNow(),
  updatedAt: timestamp("updated_at").notNull().defaultNow(),
});

export const session = pgTable(
  "session",
  {
    id: text("id").primaryKey(),
    expiresAt: timestamp("expires_at").notNull(),
    token: text("token").notNull().unique(),
    createdAt: timestamp("created_at").notNull().defaultNow(),
    updatedAt: timestamp("updated_at").notNull().defaultNow(),
    ipAddress: text("ip_address"),
    userAgent: text("user_agent"),
    userId: text("user_id")
      .notNull()
      .references(() => user.id, { onDelete: "cascade" }),
  },
  (t) => [index("session_user_id_idx").on(t.userId)],
);

export const account = pgTable(
  "account",
  {
    id: text("id").primaryKey(),
    accountId: text("account_id").notNull(),
    providerId: text("provider_id").notNull(),
    userId: text("user_id")
      .notNull()
      .references(() => user.id, { onDelete: "cascade" }),
    accessToken: text("access_token"),
    refreshToken: text("refresh_token"),
    idToken: text("id_token"),
    accessTokenExpiresAt: timestamp("access_token_expires_at"),
    refreshTokenExpiresAt: timestamp("refresh_token_expires_at"),
    scope: text("scope"),
    // Dashboard password hash managed by Better Auth (never plaintext,
    // never a broker password).
    password: text("password"),
    createdAt: timestamp("created_at").notNull().defaultNow(),
    updatedAt: timestamp("updated_at").notNull().defaultNow(),
  },
  (t) => [index("account_user_id_idx").on(t.userId)],
);

export const verification = pgTable("verification", {
  id: text("id").primaryKey(),
  identifier: text("identifier").notNull(),
  value: text("value").notNull(),
  expiresAt: timestamp("expires_at").notNull(),
  createdAt: timestamp("created_at").defaultNow(),
  updatedAt: timestamp("updated_at").defaultNow(),
});

// --- Application tables (owner-scoped) ------------------------------------
export const engineStatus = pgEnum("engine_status", ["pending_pairing", "online", "offline", "revoked"]);
export const accountMode = pgEnum("account_mode", ["demo", "real"]);
export const commandStatus = pgEnum("command_status", [
  "queued",
  "acknowledged",
  "executed",
  "rejected",
  "failed",
  "expired",
]);

export const engines = pgTable(
  "engines",
  {
    id: text("id").primaryKey(),
    userId: text("user_id")
      .notNull()
      .references(() => user.id, { onDelete: "cascade" }),
    name: text("name").notNull(),
    status: engineStatus("status").notNull().default("pending_pairing"),
    publicKeyX25519: text("public_key_x25519"),
    publicKeyEd25519: text("public_key_ed25519"),
    pairedAt: timestamp("paired_at"),
    lastHeartbeatAt: timestamp("last_heartbeat_at"),
    createdAt: timestamp("created_at").notNull().defaultNow(),
    updatedAt: timestamp("updated_at").notNull().defaultNow(),
  },
  (t) => [index("engines_user_id_idx").on(t.userId)],
);

export const accountProfiles = pgTable(
  "account_profiles",
  {
    id: text("id").primaryKey(),
    userId: text("user_id")
      .notNull()
      .references(() => user.id, { onDelete: "cascade" }),
    engineId: text("engine_id").references(() => engines.id, { onDelete: "set null" }),
    label: text("label").notNull(),
    mode: accountMode("mode").notNull().default("demo"),
    brokerServer: text("broker_server").notNull(),
    loginMasked: text("login_masked").notNull(),
    symbol: text("symbol").notNull().default("XAUUSD"),
    createdAt: timestamp("created_at").notNull().defaultNow(),
    updatedAt: timestamp("updated_at").notNull().defaultNow(),
  },
  (t) => [
    index("account_profiles_user_id_idx").on(t.userId),
    uniqueIndex("account_profiles_user_label_idx").on(t.userId, t.label),
  ],
);

export const commands = pgTable(
  "commands",
  {
    id: text("id").primaryKey(),
    userId: text("user_id")
      .notNull()
      .references(() => user.id, { onDelete: "cascade" }),
    engineId: text("engine_id")
      .notNull()
      .references(() => engines.id, { onDelete: "cascade" }),
    action: text("action").notNull(),
    params: jsonb("params").notNull().default({}),
    status: commandStatus("status").notNull().default("queued"),
    issuedAt: timestamp("issued_at").notNull().defaultNow(),
    expiresAt: timestamp("expires_at").notNull(),
    acknowledgedAt: timestamp("acknowledged_at"),
    result: jsonb("result"),
  },
  (t) => [index("commands_engine_id_idx").on(t.engineId), index("commands_user_id_idx").on(t.userId)],
);

export const events = pgTable(
  "events",
  {
    id: text("id").primaryKey(),
    engineId: text("engine_id")
      .notNull()
      .references(() => engines.id, { onDelete: "cascade" }),
    type: text("type").notNull(),
    payload: jsonb("payload").notNull().default({}),
    createdAt: timestamp("created_at").notNull().defaultNow(),
  },
  (t) => [index("events_engine_created_idx").on(t.engineId, t.createdAt)],
);

export const accountSnapshots = pgTable(
  "account_snapshots",
  {
    id: text("id").primaryKey(),
    profileId: text("profile_id")
      .notNull()
      .references(() => accountProfiles.id, { onDelete: "cascade" }),
    classification: text("classification").notNull(),
    balance: numeric("balance"),
    equity: numeric("equity"),
    margin: numeric("margin"),
    freeMargin: numeric("free_margin"),
    marginLevel: numeric("margin_level"),
    leverage: integer("leverage"),
    capturedAt: timestamp("captured_at").notNull().defaultNow(),
  },
  (t) => [index("account_snapshots_profile_idx").on(t.profileId, t.capturedAt)],
);

export const auditLog = pgTable(
  "audit_log",
  {
    id: text("id").primaryKey(),
    userId: text("user_id").references(() => user.id, { onDelete: "set null" }),
    engineId: text("engine_id").references(() => engines.id, { onDelete: "set null" }),
    action: text("action").notNull(),
    detail: jsonb("detail").notNull().default({}),
    ipAddress: text("ip_address"),
    createdAt: timestamp("created_at").notNull().defaultNow(),
  },
  (t) => [index("audit_log_user_created_idx").on(t.userId, t.createdAt)],
);

export const settings = pgTable(
  "settings",
  {
    id: text("id").primaryKey(),
    userId: text("user_id")
      .notNull()
      .references(() => user.id, { onDelete: "cascade" }),
    engineId: text("engine_id").references(() => engines.id, { onDelete: "cascade" }),
    key: text("key").notNull(),
    value: jsonb("value").notNull(),
    version: integer("version").notNull().default(1),
    updatedAt: timestamp("updated_at").notNull().defaultNow(),
  },
  (t) => [uniqueIndex("settings_user_engine_key_idx").on(t.userId, t.engineId, t.key)],
);

export const schema = {
  user,
  session,
  account,
  verification,
  engines,
  accountProfiles,
  commands,
  events,
  accountSnapshots,
  auditLog,
  settings,
};
