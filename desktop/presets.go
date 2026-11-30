package main

import (
	_ "embed"
	"encoding/json"
	"errors"
	"os"
	"path/filepath"

	"github.com/egoist/mygo"
)

//go:embed presets.json
var presetData []byte

type Preset struct {
	ID    string `json:"id"`
	Label string `json:"label"`
	Group string `json:"group"`
}

func presetCatalog() ([]Preset, error) {
	var items []Preset
	err := json.Unmarshal(presetData, &items)
	return items, err
}

func (d *Desktop) Presets() ([]Preset, error) {
	return presetCatalog()
}

func (d *Desktop) ChoosePreset(id string) (Selection, error) {
	d.mu.Lock()
	defer d.mu.Unlock()
	root, err := mygo.App.Path(mygo.PathResources)
	if err != nil {
		return Selection{}, err
	}
	return d.choosePreset(root, id)
}

func (d *Desktop) choosePreset(root, id string) (Selection, error) {
	items, err := presetCatalog()
	if err != nil {
		return Selection{}, err
	}
	for _, item := range items {
		if id != item.ID {
			continue
		}
		path := filepath.Join(root, "libra-presets", item.ID+".yml")
		info, err := os.Stat(path)
		if err != nil || !info.Mode().IsRegular() {
			return Selection{}, errors.New("内置样例缺失。请检查安装包或选择自备 YAML。")
		}
		return d.applySelection(&d.config, []string{path}), nil
	}
	return Selection{}, errors.New("找不到所选内置样例。")
}
