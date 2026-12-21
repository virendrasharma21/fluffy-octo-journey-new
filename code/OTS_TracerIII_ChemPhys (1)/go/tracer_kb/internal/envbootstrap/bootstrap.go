// Package envbootstrap loads a repo-root .env file into the process environment
// when keys are not already set (shell exports and OS env take precedence).
package envbootstrap

import (
	"bufio"
	"os"
	"path/filepath"
	"strings"
)

// LoadDotenv walks upward from startDir (or cwd when empty) looking for .env
// and applies KEY=value lines. Does nothing if no file is found.
func LoadDotenv(startDir string) {
	dir := startDir
	if dir == "" {
		dir, _ = os.Getwd()
	}
	for i := 0; i < 12 && dir != ""; i++ {
		p := filepath.Join(dir, ".env")
		if tryLoadFile(p) {
			return
		}
		parent := filepath.Dir(dir)
		if parent == dir {
			break
		}
		dir = parent
	}
}

func tryLoadFile(path string) bool {
	f, err := os.Open(path)
	if err != nil {
		return false
	}
	defer f.Close()

	sc := bufio.NewScanner(f)
	for sc.Scan() {
		line := strings.TrimSpace(sc.Text())
		if line == "" || strings.HasPrefix(line, "#") {
			continue
		}
		eq := strings.IndexByte(line, '=')
		if eq <= 0 {
			continue
		}
		key := strings.TrimSpace(line[:eq])
		if key == "" {
			continue
		}
		val := strings.TrimSpace(line[eq+1:])
		val = trimQuotes(val)
		if os.Getenv(key) == "" && val != "" {
			_ = os.Setenv(key, val)
		}
	}
	_ = sc.Err()
	return true
}

func trimQuotes(s string) string {
	if len(s) >= 2 {
		if s[0] == '"' && s[len(s)-1] == '"' {
			return s[1 : len(s)-1]
		}
		if s[0] == '\'' && s[len(s)-1] == '\'' {
			return s[1 : len(s)-1]
		}
	}
	return s
}
