"""Realistic code snippet generator."""

from __future__ import annotations

import random

_PYTHON_SNIPPETS = [
    '''\
async def authenticate(request: Request) -> User:
    token = request.headers.get("Authorization", "").removeprefix("Bearer ")
    if not token:
        raise HTTPException(status_code=401, detail="Missing token")
    payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
    user = await db.users.find_one({"id": payload["sub"]})
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid token")
    return User(**user)''',
    '''\
class ConnectionPool:
    def __init__(self, dsn: str, min_size: int = 5, max_size: int = 20):
        self._dsn = dsn
        self._min_size = min_size
        self._max_size = max_size
        self._pool: asyncio.Queue[Connection] = asyncio.Queue(maxsize=max_size)
        self._size = 0
        self._lock = asyncio.Lock()

    async def acquire(self) -> Connection:
        try:
            return self._pool.get_nowait()
        except asyncio.QueueEmpty:
            async with self._lock:
                if self._size < self._max_size:
                    conn = await self._create_connection()
                    self._size += 1
                    return conn
            return await self._pool.get()''',
    '''\
def retry_with_backoff(
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
) -> Callable:
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return await func(*args, **kwargs)
                except TransientError as e:
                    if attempt == max_retries - 1:
                        raise
                    delay = min(base_delay * (2 ** attempt), max_delay)
                    delay *= 1 + random.random() * 0.1
                    logger.warning(f"Retry {attempt + 1}/{max_retries}: {e}")
                    await asyncio.sleep(delay)
        return wrapper
    return decorator''',
    '''\
@router.post("/api/v2/webhooks")
async def create_webhook(
    payload: WebhookCreate,
    current_user: User = Depends(get_current_user),
    db: Database = Depends(get_db),
) -> WebhookResponse:
    webhook = Webhook(
        url=str(payload.url),
        events=payload.events,
        secret=secrets.token_urlsafe(32),
        owner_id=current_user.id,
        created_at=datetime.utcnow(),
    )
    await db.webhooks.insert_one(webhook.model_dump())
    await event_bus.publish("webhook.created", {"id": webhook.id})
    return WebhookResponse.from_model(webhook)''',
    '''\
class RateLimiter:
    """Sliding window rate limiter backed by Redis."""

    def __init__(self, redis: Redis, limit: int, window: int):
        self.redis = redis
        self.limit = limit
        self.window = window

    async def is_allowed(self, key: str) -> bool:
        now = time.time()
        pipe = self.redis.pipeline()
        pipe.zremrangebyscore(key, 0, now - self.window)
        pipe.zadd(key, {str(now): now})
        pipe.zcard(key)
        pipe.expire(key, self.window)
        results = await pipe.execute()
        return results[2] <= self.limit''',
]

_TYPESCRIPT_SNIPPETS = [
    '''\
export async function fetchWithRetry<T>(
  url: string,
  options: RequestInit = {},
  retries = 3,
): Promise<T> {
  for (let attempt = 0; attempt < retries; attempt++) {
    try {
      const response = await fetch(url, {
        ...options,
        headers: {
          "Content-Type": "application/json",
          ...options.headers,
        },
      });
      if (!response.ok) throw new HttpError(response.status);
      return (await response.json()) as T;
    } catch (error) {
      if (attempt === retries - 1) throw error;
      await sleep(Math.pow(2, attempt) * 1000);
    }
  }
  throw new Error("Unreachable");
}''',
    '''\
interface CacheEntry<T> {
  value: T;
  expiresAt: number;
  staleAt: number;
}

export class StaleWhileRevalidateCache<T> {
  private cache = new Map<string, CacheEntry<T>>();
  private pending = new Map<string, Promise<T>>();

  constructor(
    private readonly fetcher: (key: string) => Promise<T>,
    private readonly ttl: number = 300_000,
    private readonly staleTtl: number = 60_000,
  ) {}

  async get(key: string): Promise<T> {
    const entry = this.cache.get(key);
    const now = Date.now();
    if (entry && now < entry.expiresAt) {
      if (now > entry.staleAt) this.revalidate(key);
      return entry.value;
    }
    return this.revalidate(key);
  }
}''',
    '''\
export function createWebSocketHandler(server: Server) {
  const wss = new WebSocketServer({ server, path: "/ws" });
  const rooms = new Map<string, Set<WebSocket>>();

  wss.on("connection", (ws, req) => {
    const userId = authenticateWs(req);
    const roomId = new URL(req.url!, "ws://localhost").searchParams.get("room");
    if (!roomId) return ws.close(4001, "Missing room");

    if (!rooms.has(roomId)) rooms.set(roomId, new Set());
    rooms.get(roomId)!.add(ws);

    ws.on("message", (data) => {
      const msg = JSON.parse(data.toString());
      broadcast(rooms.get(roomId)!, { ...msg, userId }, ws);
    });

    ws.on("close", () => {
      rooms.get(roomId)?.delete(ws);
      if (rooms.get(roomId)?.size === 0) rooms.delete(roomId);
    });
  });
}''',
    '''\
const userRouter = new Router();

userRouter.get("/:id", async (ctx) => {
  const user = await prisma.user.findUnique({
    where: { id: ctx.params.id },
    include: { posts: { take: 10, orderBy: { createdAt: "desc" } } },
  });
  if (!user) throw new NotFoundError("User not found");
  ctx.body = { data: sanitizeUser(user) };
});

userRouter.patch("/:id", requireAuth, async (ctx) => {
  const updates = validateUserUpdate(ctx.request.body);
  const user = await prisma.user.update({
    where: { id: ctx.params.id },
    data: { ...updates, updatedAt: new Date() },
  });
  await invalidateCache(`user:${user.id}`);
  ctx.body = { data: sanitizeUser(user) };
});''',
]

_RUST_SNIPPETS = [
    '''\
impl<T: Send + Sync> ConnectionPool<T> {
    pub async fn acquire(&self) -> Result<PooledConnection<T>, PoolError> {
        let permit = self.semaphore.acquire().await
            .map_err(|_| PoolError::Closed)?;

        let conn = {
            let mut idle = self.idle.lock().await;
            idle.pop_front()
        };

        match conn {
            Some(conn) if conn.is_valid().await => {
                Ok(PooledConnection::new(conn, permit, self.clone()))
            }
            _ => {
                let conn = self.factory.create().await?;
                Ok(PooledConnection::new(conn, permit, self.clone()))
            }
        }
    }

    pub async fn release(&self, conn: T) {
        let mut idle = self.idle.lock().await;
        if idle.len() < self.max_idle {
            idle.push_back(conn);
        }
    }
}''',
    '''\
#[derive(Debug, Serialize, Deserialize)]
pub struct Config {
    pub server: ServerConfig,
    pub database: DatabaseConfig,
    pub redis: Option<RedisConfig>,
    pub logging: LoggingConfig,
}

impl Config {
    pub fn load() -> Result<Self, ConfigError> {
        let env = std::env::var("APP_ENV").unwrap_or_else(|_| "development".into());
        let config = config::Config::builder()
            .add_source(config::File::with_name("config/default"))
            .add_source(config::File::with_name(&format!("config/{env}")).required(false))
            .add_source(config::Environment::with_prefix("APP").separator("__"))
            .build()?;
        config.try_deserialize().map_err(ConfigError::from)
    }
}''',
    '''\
pub async fn handle_request(
    State(state): State<AppState>,
    Json(payload): Json<CreateTaskRequest>,
) -> Result<Json<TaskResponse>, AppError> {
    let task = Task {
        id: Uuid::new_v4(),
        title: payload.title,
        status: TaskStatus::Pending,
        priority: payload.priority.unwrap_or(Priority::Medium),
        created_at: Utc::now(),
        updated_at: Utc::now(),
    };

    sqlx::query!(
        r#"INSERT INTO tasks (id, title, status, priority, created_at, updated_at)
           VALUES ($1, $2, $3, $4, $5, $6)"#,
        task.id, task.title, task.status as _, task.priority as _,
        task.created_at, task.updated_at,
    )
    .execute(&state.db)
    .await
    .map_err(AppError::Database)?;

    state.event_tx.send(Event::TaskCreated(task.id)).await?;
    Ok(Json(TaskResponse::from(task)))
}''',
]


def random_python_snippet() -> str:
    return random.choice(_PYTHON_SNIPPETS)


def random_typescript_snippet() -> str:
    return random.choice(_TYPESCRIPT_SNIPPETS)


def random_rust_snippet() -> str:
    return random.choice(_RUST_SNIPPETS)
