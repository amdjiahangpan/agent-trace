#!/bin/bash
# 回收站自动清理脚本
# 清理 30 天前的备份文件

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ARCHIVE_DIR="$(cd "$SCRIPT_DIR/.." && pwd)/_archive"
CLEANUP_LOG="$ARCHIVE_DIR/.cleanup-log"
RETENTION_DAYS=30

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 使用说明
usage() {
    cat << EOF
用法: $0 [选项]

回收站清理脚本 - 清理 30 天前的备份

选项:
    --dry-run       预览模式，不实际删除
    --force-all     强制清理所有备份（危险！）
    --retention N   自定义保留天数（默认 30）
    -h, --help      显示此帮助信息

示例:
    $0                      # 清理 30 天前的备份
    $0 --dry-run            # 预览将被清理的内容
    $0 --retention 60       # 保留 60 天
    $0 --force-all          # 清空回收站（危险！）

EOF
    exit 0
}

# 日志函数
log() {
    local level=$1
    shift
    local message="$*"
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    echo "[$timestamp] [$level] $message" | tee -a "$CLEANUP_LOG"
}

# 检查回收站目录
if [ ! -d "$ARCHIVE_DIR" ]; then
    echo -e "${YELLOW}回收站目录不存在: $ARCHIVE_DIR${NC}"
    echo "无需清理"
    exit 0
fi

# 解析参数
DRY_RUN=false
FORCE_ALL=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --dry-run)
            DRY_RUN=true
            shift
            ;;
        --force-all)
            FORCE_ALL=true
            shift
            ;;
        --retention)
            RETENTION_DAYS="$2"
            shift 2
            ;;
        -h|--help)
            usage
            ;;
        *)
            echo -e "${RED}未知选项: $1${NC}"
            usage
            ;;
    esac
done

# 强制清理所有
if [ "$FORCE_ALL" = true ]; then
    echo -e "${RED}⚠️  警告：即将清空整个回收站！${NC}"
    read -p "确定要继续吗？(输入 YES 确认): " confirm
    if [ "$confirm" != "YES" ]; then
        echo "已取消"
        exit 0
    fi

    if [ "$DRY_RUN" = true ]; then
        echo -e "${YELLOW}[预览模式] 将删除所有内容：${NC}"
        find "$ARCHIVE_DIR" -mindepth 1 -maxdepth 1 -type d
    else
        log "WARN" "强制清理整个回收站"
        find "$ARCHIVE_DIR" -mindepth 1 -maxdepth 1 -type d -exec rm -rf {} +
        echo -e "${GREEN}✅ 回收站已清空${NC}"
        log "INFO" "回收站已清空"
    fi
    exit 0
fi

# 计算过期日期
CUTOFF_DATE=$(date -d "$RETENTION_DAYS days ago" '+%Y-%m-%d' 2>/dev/null || date -v-${RETENTION_DAYS}d '+%Y-%m-%d')

echo "=================================="
echo "回收站清理脚本"
echo "=================================="
echo "回收站位置: $ARCHIVE_DIR"
echo "保留天数: $RETENTION_DAYS 天"
echo "过期日期: $CUTOFF_DATE 之前"
echo "模式: $([ "$DRY_RUN" = true ] && echo '预览（不实际删除）' || echo '实际清理')"
echo "=================================="
echo

# 查找过期目录
EXPIRED_DIRS=()
TOTAL_SIZE=0

for dir in "$ARCHIVE_DIR"/*/; do
    if [ ! -d "$dir" ]; then
        continue
    fi

    dir_name=$(basename "$dir")

    # 跳过非日期格式目录
    if [[ ! "$dir_name" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]]; then
        continue
    fi

    # 比较日期
    if [[ "$dir_name" < "$CUTOFF_DATE" ]]; then
        EXPIRED_DIRS+=("$dir")
        dir_size=$(du -sh "$dir" 2>/dev/null | cut -f1)
        TOTAL_SIZE=$((TOTAL_SIZE + $(du -s "$dir" 2>/dev/null | cut -f1)))
        echo -e "${YELLOW}[过期] $dir_name ($dir_size)${NC}"
    fi
done

# 没有过期目录
if [ ${#EXPIRED_DIRS[@]} -eq 0 ]; then
    echo -e "${GREEN}✅ 没有过期的备份需要清理${NC}"
    log "INFO" "没有过期备份（保留期 $RETENTION_DAYS 天）"
    exit 0
fi

# 显示统计
TOTAL_SIZE_MB=$((TOTAL_SIZE / 1024))
echo
echo "=================================="
echo "统计信息"
echo "=================================="
echo "过期目录数: ${#EXPIRED_DIRS[@]}"
echo "将释放空间: ${TOTAL_SIZE_MB} MB"
echo "=================================="
echo

# 预览模式
if [ "$DRY_RUN" = true ]; then
    echo -e "${YELLOW}[预览模式] 将删除以下目录：${NC}"
    printf '%s\n' "${EXPIRED_DIRS[@]}"
    echo
    echo "执行 $0 (不带 --dry-run) 以实际删除"
    exit 0
fi

# 确认删除
read -p "确定要删除这些备份吗？(y/N): " confirm
if [[ ! "$confirm" =~ ^[Yy]$ ]]; then
    echo "已取消"
    exit 0
fi

# 执行清理
echo
echo "正在清理..."
CLEANED_COUNT=0

for dir in "${EXPIRED_DIRS[@]}"; do
    dir_name=$(basename "$dir")
    if rm -rf "$dir"; then
        echo -e "${GREEN}✅ 已删除: $dir_name${NC}"
        log "INFO" "已清理过期备份: $dir_name"
        CLEANED_COUNT=$((CLEANED_COUNT + 1))
    else
        echo -e "${RED}❌ 删除失败: $dir_name${NC}"
        log "ERROR" "删除失败: $dir_name"
    fi
done

echo
echo "=================================="
echo "清理完成"
echo "=================================="
echo "已删除: $CLEANED_COUNT 个目录"
echo "释放空间: ${TOTAL_SIZE_MB} MB"
echo "=================================="

log "INFO" "清理完成：删除 $CLEANED_COUNT 个目录，释放 ${TOTAL_SIZE_MB} MB"
