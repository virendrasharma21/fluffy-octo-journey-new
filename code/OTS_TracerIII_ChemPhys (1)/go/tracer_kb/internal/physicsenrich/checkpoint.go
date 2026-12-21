package physicsenrich

import (
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"strings"
)

// safeFilename returns a filesystem-safe filename for batchID.
// If the ID would exceed 200 chars as a filename, it is truncated and a short hash suffix appended.
func safeFilename(batchID string) string {
	if len(batchID) <= 200 {
		return batchID
	}
	h := sha256.Sum256([]byte(batchID))
	return batchID[:190] + "_" + hex.EncodeToString(h[:4])
}

// CheckpointPath returns the JSON path for one batch checkpoint.
func CheckpointPath(dir, batchID string) string {
	return filepath.Join(dir, safeFilename(batchID)+".json")
}

// CheckpointExists reports whether a checkpoint file is present.
func CheckpointExists(dir, batchID string) bool {
	st, err := os.Stat(CheckpointPath(dir, batchID))
	return err == nil && !st.IsDir()
}

// SaveCheckpoint writes []Pass1Result for one batch.
func SaveCheckpoint(dir, batchID string, results []Pass1Result) error {
	if err := os.MkdirAll(dir, 0o755); err != nil {
		return fmt.Errorf("checkpoint mkdir: %w", err)
	}
	raw, err := json.MarshalIndent(results, "", "  ")
	if err != nil {
		return fmt.Errorf("checkpoint marshal: %w", err)
	}
	path := CheckpointPath(dir, batchID)
	if err := os.WriteFile(path, raw, 0o644); err != nil {
		return fmt.Errorf("checkpoint write %q: %w", path, err)
	}
	return nil
}

// LoadCheckpoint reads one batch checkpoint file.
func LoadCheckpoint(dir, batchID string) ([]Pass1Result, error) {
	path := CheckpointPath(dir, batchID)
	raw, err := os.ReadFile(path)
	if err != nil {
		return nil, fmt.Errorf("checkpoint read %q: %w", path, err)
	}
	var results []Pass1Result
	if err := json.Unmarshal(raw, &results); err != nil {
		return nil, fmt.Errorf("checkpoint json %q: %w", path, err)
	}
	return results, nil
}

// LoadAllCheckpoints loads every *.json file in dir keyed by filename stem (batch_id).
func LoadAllCheckpoints(dir string) (map[string][]Pass1Result, error) {
	pattern := filepath.Join(dir, "*.json")
	matches, err := filepath.Glob(pattern)
	if err != nil {
		return nil, fmt.Errorf("checkpoint glob: %w", err)
	}
	out := make(map[string][]Pass1Result, len(matches))
	for _, path := range matches {
		base := filepath.Base(path)
		if !strings.HasSuffix(base, ".json") {
			continue
		}
		batchID := strings.TrimSuffix(base, ".json")
		raw, err := os.ReadFile(path)
		if err != nil {
			return nil, fmt.Errorf("checkpoint read %q: %w", path, err)
		}
		var results []Pass1Result
		if err := json.Unmarshal(raw, &results); err != nil {
			return nil, fmt.Errorf("checkpoint json %q: %w", path, err)
		}
		out[batchID] = results
	}
	return out, nil
}
