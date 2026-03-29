# 单页游戏部署技能

## 描述

快速部署单页 HTML 游戏到 HTTP 服务器，支持端口配置和文件重命名。适用于任何纯 HTML/CSS/JavaScript 的单页应用。

## 适用场景

- 部署单页 HTML 游戏
- 快速预览本地 HTML 文件
- 临时 HTTP 服务器部署
- 端口 80/8080 或自定义端口部署

## 使用方法

### 基本流程

1. **准备 HTML 文件** - 确保有完整的单页 HTML 文件
2. **停止旧服务**（如果需要）- 清理之前的 HTTP 服务器
3. **重命名文件**（可选）- 将文件重命名为易记的名称
4. **启动服务器** - 使用 Python HTTP 服务器在指定端口启动
5. **获取访问地址** - 提供公网 IP 和完整 URL

### 详细步骤

#### 1. 检查并停止旧服务

```bash
# 停止 Python HTTP 服务器
pkill -f "python3 -m http.server"
```

#### 2. 重命名文件（可选）

```bash
# 将中文文件名改为英文
mv "旧文件名.html" "game.html"
```

#### 3. 启动 HTTP 服务器

```bash
# 在 8080 端口启动（普通用户）
cd /path/to/files
python3 -m http.server 8080

# 在 80 端口启动（需要 root）
cd /path/to/files
sudo python3 -m http.server 80
```

#### 4. 获取公网 IP

```bash
# 获取公网 IP
curl -s ifconfig.me
# 或
curl -s ipinfo.io/ip
```

#### 5. 访问地址

```
http://<公网IP>:<端口>/<文件名>.html
```

## 示例：完整部署流程

```bash
# 1. 进入工作目录
cd /root/.openclaw/workspace

# 2. 停止旧服务
pkill -f "python3 -m http.server"

# 3. 重命名文件
mv "绩效大逃杀.html" "game.html"

# 4. 在 80 端口启动服务器（后台运行）
sudo python3 -m http.server 80 &

# 5. 获取公网 IP
curl -s ifconfig.me

# 输出访问地址
echo "访问地址: http://$(curl -s ifconfig.me)/game.html"
```

## 技术说明

### Python HTTP 服务器

- **优点**：无需安装，Python 自带
- **缺点**：单线程，性能有限，适合开发/测试
- **适用**：临时部署、快速预览、内部使用

### 后台运行

使用 `&` 在后台运行，或使用 OpenClaw 的 `background: true` 参数。

### 端口选择

- **80 端口**：标准 HTTP 端口，URL 无需写端口
- **8080 端口**：常用替代端口，无需 root 权限
- **其他端口**：1024 以上端口无需 root 权限

## 注意事项

1. **防火墙**：确保云服务器安全组/防火墙开放对应端口
2. **权限**：80 端口需要 root 权限
3. **进程管理**：使用 `pkill` 或 `kill` 停止旧进程
4. **文件路径**：确保在正确的目录启动服务器

## 故障排查

### 端口被占用

```bash
# 查看端口占用
lsof -i :80
# 或
netstat -tlnp | grep :80

# 杀掉占用进程
kill -9 <PID>
```

### 无法访问

1. 检查防火墙/安全组规则
2. 确认服务器正在运行
3. 检查公网 IP 是否正确
4. 确认文件路径和名称

### 权限问题

```bash
# 使用 sudo 启动 80 端口
sudo python3 -m http.server 80

# 或使用其他端口（无需 root）
python3 -m http.server 8080
```

## 相关技能

- （可添加其他相关技能链接）

## 更新日志

- 2026-03-28：初始版本，支持 Python HTTP 服务器部署
