#!/usr/bin/env bash

# ============================================================================
# Semantic Kernel Tutorial - Run Script (macOS/Linux)
# ============================================================================
# Usage:
#   ./run.sh stage1    - Run Stage 1
#   ./run.sh stage2    - Run Stage 2
#   ./run.sh stage3    - Run Stage 3
#   ./run.sh stage4    - Run Stage 4
#   ./run.sh stage5    - Run Stage 5 (requires MCP server)
#   ./run.sh mcp       - Run MCP server only
# ============================================================================

set -e  # Exit on any error

# Navigate to script directory
cd "$(dirname "$0")"

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

# Check if virtual environment exists
check_venv() {
    if [ ! -d ".venv" ]; then
        print_error "Virtual environment not found!"
        echo ""
        echo "Please run the setup script first:"
        echo "  ./setup.sh"
        echo ""
        exit 1
    fi
}

# Check if .env file exists and is configured
check_env() {
    if [ ! -f ".env" ]; then
        print_error ".env file not found!"
        echo ""
        echo "Please run the setup script first:"
        echo "  ./setup.sh"
        echo ""
        exit 1
    fi
    
    if grep -q "your-resource-name" .env || grep -q "your-api-key-here" .env; then
        print_warning "Azure OpenAI credentials not configured!"
        echo ""
        echo "Please edit .env file with your actual credentials:"
        echo "  nano .env"
        echo ""
        read -p "Continue anyway? (y/n) " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            exit 1
        fi
    fi
}

# Activate virtual environment
activate_venv() {
    # Works with both bash and zsh
    source .venv/bin/activate
    
    if [[ "$VIRTUAL_ENV" != "" ]]; then
        print_success "Virtual environment activated"
    else
        print_warning "Virtual environment activation uncertain"
    fi
}

# Run a stage
run_stage() {
    local stage=$1
    local script="stage${stage}_*.py"
    
    # Find the script file
    local file=$(ls $script 2>/dev/null | head -n 1)
    
    if [ -z "$file" ]; then
        print_error "Stage $stage not found!"
        echo ""
        echo "Available stages: stage1, stage2, stage3, stage4, stage5"
        exit 1
    fi
    
    echo "============================================================"
    echo "  Running: $file"
    echo "============================================================"
    echo ""
    
    python "$file"
}

# Run MCP server
run_mcp() {
    echo "============================================================"
    echo "  Starting MCP Notes Server"
    echo "============================================================"
    echo ""
    print_info "The server will run on http://localhost:8000"
    print_info "Press Ctrl+C to stop the server"
    echo ""
    
    python mcp_notes_server.py
}

# Show usage
show_usage() {
    echo "============================================================"
    echo "  Semantic Kernel Tutorial - Run Script"
    echo "============================================================"
    echo ""
    echo "Usage: $0 <command>"
    echo ""
    echo "Commands:"
    echo "  stage1    Run Stage 1: Basic Azure OpenAI Connection"
    echo "  stage2    Run Stage 2: Simple Skills"
    echo "  stage3    Run Stage 3: Multi-Skill Orchestration"
    echo "  stage4    Run Stage 4: Planner/Agent Behavior"
    echo "  stage5    Run Stage 5: MCP Tool Integration"
    echo "  mcp       Run MCP Server (for Stage 5)"
    echo ""
    echo "Examples:"
    echo "  $0 stage1"
    echo "  $0 mcp"
    echo ""
}

# Main execution
main() {
    if [ $# -eq 0 ]; then
        show_usage
        exit 1
    fi
    
    local command=$1
    
    case $command in
        stage1|stage2|stage3|stage4|stage5)
            check_venv
            check_env
            activate_venv
            
            # Extract stage number
            stage_num=${command#stage}
            run_stage "$stage_num"
            ;;
        mcp)
            check_venv
            activate_venv
            run_mcp
            ;;
        help|--help|-h)
            show_usage
            ;;
        *)
            print_error "Unknown command: $command"
            echo ""
            show_usage
            exit 1
            ;;
    esac
}

# Run main function
main "$@"
