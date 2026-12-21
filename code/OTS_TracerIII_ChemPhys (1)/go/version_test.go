package orchestrator

import "testing"

func TestModuleVersionNonEmpty(t *testing.T) {
	t.Helper()
	if ModuleVersion == "" {
		t.Fatal("ModuleVersion must not be empty")
	}
}
