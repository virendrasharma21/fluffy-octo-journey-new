package orchestrator

import (
	"strings"
	"testing"
)

func BenchmarkStringConcatSmall(b *testing.B) {
	b.ReportAllocs()
	for b.Loop() {
		_ = strings.Join([]string{ModuleVersion, "orchestrator", "go"}, ":")
	}
}
