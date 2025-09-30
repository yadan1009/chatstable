# 🚀 GitHub 部署指南

## ✅ 已完成的步骤

1. ✅ 创建了 `.gitignore` 文件，排除敏感信息：
   - `.env` 文件（包含真实 API keys）
   - `prompt_log.txt`（提示词日志）
   - `stable-diffusion-webui/`（第三方项目）
   - 其他临时文件和缓存

2. ✅ 初始化了 Git 仓库

3. ✅ 添加并提交了所有必要文件

4. ✅ 配置了远程仓库：`https://github.com/yadan1009/chatstable.git`

## 📝 待完成的步骤

### 推送代码到 GitHub

打开一个**新的** PowerShell 窗口，然后执行：

```powershell
cd C:\Users\鸭蛋\Desktop\chatstable
git push -u origin main
```

### 如果需要身份验证

GitHub 现在要求使用 Personal Access Token (PAT) 而不是密码。

#### 方法 1：使用 GitHub CLI（推荐）
```powershell
# 安装 GitHub CLI
winget install --id GitHub.cli

# 登录
gh auth login

# 推送代码
git push -u origin main
```

#### 方法 2：使用 Personal Access Token
1. 访问：https://github.com/settings/tokens
2. 点击 "Generate new token (classic)"
3. 选择权限：`repo` (完整仓库权限)
4. 生成并复制 token
5. 推送时使用 token 作为密码：
   ```powershell
   git push -u origin main
   # Username: yadan1009
   # Password: [粘贴你的 token]
   ```

#### 方法 3：使用 SSH（长期推荐）
```powershell
# 生成 SSH key
ssh-keygen -t ed25519 -C "yadan1009@users.noreply.github.com"

# 添加到 GitHub
# 1. 复制公钥内容：
cat ~/.ssh/id_ed25519.pub

# 2. 访问：https://github.com/settings/ssh/new
# 3. 粘贴公钥并保存

# 4. 更改远程仓库 URL
git remote set-url origin git@github.com:yadan1009/chatstable.git

# 5. 推送
git push -u origin main
```

## 🔒 安全检查清单

确保以下文件**不会**被推送到 GitHub：

- ❌ `.env` （包含真实 API keys）
- ❌ `prompt_log.txt`
- ❌ 任何包含真实 API keys 的文件
- ✅ `config_template.env`（模板文件，可以推送）

## 📦 推送成功后

访问你的仓库查看：
https://github.com/yadan1009/chatstable

其他用户可以通过以下方式使用你的项目：

```bash
git clone https://github.com/yadan1009/chatstable.git
cd chatstable
pip install -r requirements.txt
cp config_template.env .env
# 编辑 .env 文件填入 API keys
python run.py
```

## 💡 提示

- 第一次推送后，以后只需要：`git push`
- 提交新更改：
  ```powershell
  git add .
  git commit -m "你的提交信息"
  git push
  ```

---

**注意**：`.env` 文件永远不应该被提交到 Git！如果不小心提交了，需要：
1. 立即撤销提交
2. 重新生成所有 API keys
3. 使用 `git filter-branch` 或 `BFG Repo-Cleaner` 清除历史记录