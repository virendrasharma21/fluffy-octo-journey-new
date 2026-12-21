package enrichment

import (
	"encoding/json"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
)

const defaultNotebookLMConfigName = "notebooklm-config.json"

// notebookLMConfigJSON is the subset of fields ingest needs from notebooklm-config.json.
type notebookLMConfigJSON struct {
	NotebookID string `json:"notebook_id"`
}

// ResolveNotebookLMConfigPath returns an absolute path to an existing config file.
// It tries: absolute path as given, cwd-relative, each ancestor directory up to root,
// then TRACER_REPO_ROOT if set.
func ResolveNotebookLMConfigPath(relOrAbs string) (string, error) {
	p := strings.TrimSpace(relOrAbs)
	if p == "" {
		p = defaultNotebookLMConfigName
	}
	if filepath.IsAbs(p) {
		if st, err := os.Stat(p); err != nil {
			return "", fmt.Errorf("notebooklm config %q: %w", p, err)
		} else if st.IsDir() {
			return "", fmt.Errorf("notebooklm config %q is a directory", p)
		}
		return filepath.Clean(p), nil
	}

	cwd, err := os.Getwd()
	if err != nil {
		cwd = "."
	}
	seen := make(map[string]struct{})
	var candidates []string
	add := func(dir string) {
		c := filepath.Join(dir, p)
		if _, ok := seen[c]; ok {
			return
		}
		seen[c] = struct{}{}
		candidates = append(candidates, c)
	}
	for dir := cwd; ; {
		add(dir)
		parent := filepath.Dir(dir)
		if parent == dir {
			break
		}
		dir = parent
	}
	if root := strings.TrimSpace(os.Getenv("TRACER_REPO_ROOT")); root != "" {
		add(root)
	}
	for _, c := range candidates {
		if st, err := os.Stat(c); err == nil && !st.IsDir() {
			return filepath.Abs(c)
		}
	}
	return "", fmt.Errorf("notebooklm config not found (searched from cwd upward): %q", p)
}

// LoadNotebookIDFromConfig reads notebook_id from a resolved config JSON file.
func LoadNotebookIDFromConfig(configAbs string) (string, error) {
	data, err := os.ReadFile(configAbs)
	if err != nil {
		return "", fmt.Errorf("read notebooklm config: %w", err)
	}
	var cfg notebookLMConfigJSON
	if err := json.Unmarshal(data, &cfg); err != nil {
		return "", fmt.Errorf("parse notebooklm config: %w", err)
	}
	if strings.TrimSpace(cfg.NotebookID) == "" {
		return "", fmt.Errorf("notebook_id missing or empty in %s", configAbs)
	}
	return strings.TrimSpace(cfg.NotebookID), nil
}

// ResolveNotebookLMMCPExecutable returns the MCP server binary path and any prefix CLI args
// (from NOTEBOOKLM_MCP_COMMAND) that must appear before --config ... server.
func ResolveNotebookLMMCPExecutable() (exe string, prefixArgs []string, err error) {
	raw := strings.TrimSpace(os.Getenv("NOTEBOOKLM_MCP_COMMAND"))
	if raw != "" {
		parts := strings.Fields(raw)
		if len(parts) == 0 {
			return "", nil, fmt.Errorf("NOTEBOOKLM_MCP_COMMAND is empty after trim")
		}
		first := parts[0]
		prefix := parts[1:]
		resolved, err := resolveSingleExecutable(first)
		if err != nil {
			return "", nil, fmt.Errorf("NOTEBOOKLM_MCP_COMMAND first token %q: %w", first, err)
		}
		return resolved, prefix, nil
	}
	for _, name := range []string{"notebooklm-mcp", "notebooklm-mcp-cli"} {
		if p, e := exec.LookPath(name); e == nil {
			return p, nil, nil
		}
	}
	return "", nil, fmt.Errorf("notebooklm MCP not on PATH (tried notebooklm-mcp, notebooklm-mcp-cli); "+
		"install e.g. `uv tool install notebooklm-mcp-cli` or set NOTEBOOKLM_MCP_COMMAND to the full path")
}

func resolveSingleExecutable(first string) (string, error) {
	if filepath.IsAbs(first) {
		if st, err := os.Stat(first); err != nil {
			return "", err
		} else if st.IsDir() {
			return "", fmt.Errorf("is a directory")
		}
		return filepath.Clean(first), nil
	}
	if strings.HasPrefix(first, "./") || strings.HasPrefix(first, "../") {
		abs, err := filepath.Abs(first)
		if err != nil {
			return "", err
		}
		if st, err := os.Stat(abs); err != nil {
			return "", err
		} else if st.IsDir() {
			return "", fmt.Errorf("is a directory")
		}
		return abs, nil
	}
	return exec.LookPath(first)
}
