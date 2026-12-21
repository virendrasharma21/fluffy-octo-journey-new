package physicsgraph

import (
	"encoding/json"
	"fmt"
	"os"
)

// UnitInfo is one resolved unit (param or return) from the F0 unit_metadata.json
// sidecar. The corpus's own _unit_parse produced these; Go never re-resolves
// units (single source of truth, no drift).
type UnitInfo struct {
	Unit         string    `json:"unit"`
	FactorSI     *float64  `json:"factor_si"`
	Dim7         []float64 `json:"dim7"`
	QuantityKind string    `json:"quantity_kind"`
	OK           bool      `json:"ok"`
	Offset       bool      `json:"offset,omitempty"`
	NonSI        bool      `json:"non_si,omitempty"`
}

// FuncUnits is the sidecar record for one function.
type FuncUnits struct {
	Decorated        bool                 `json:"decorated"`
	ReturnUnit       *string              `json:"return_unit"`
	Return           *UnitInfo            `json:"return"`
	ReturnUnits      map[string]*UnitInfo `json:"return_units"` // per-output-path units for multi-output (dict/tuple) functions; a nil entry = non-dimensional output
	Params           map[string]UnitInfo  `json:"params"`
	RequiresDataFile []string             `json:"requires_data_file"`
}

// UnitMetadata is the whole sidecar.
type UnitMetadata struct {
	Functions map[string]FuncUnits `json:"functions"`
}

// LoadUnitMetadata reads the F0 sidecar. An empty path yields an empty (but
// non-nil) metadata so the parser still produces an IR with unit_unknown typing.
func LoadUnitMetadata(path string) (*UnitMetadata, error) {
	if path == "" {
		return &UnitMetadata{Functions: map[string]FuncUnits{}}, nil
	}
	raw, err := os.ReadFile(path)
	if err != nil {
		return nil, fmt.Errorf("read unit_metadata: %w", err)
	}
	var um UnitMetadata
	if err := json.Unmarshal(raw, &um); err != nil {
		return nil, fmt.Errorf("unit_metadata json: %w", err)
	}
	if um.Functions == nil {
		um.Functions = map[string]FuncUnits{}
	}
	return &um, nil
}

func (um *UnitMetadata) forFunc(name string) (FuncUnits, bool) {
	fu, ok := um.Functions[name]
	return fu, ok
}
