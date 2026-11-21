// 可选类别与 DLC 的参考集合状态：
// - 可选类别与 DLC 不进入必收 352，也不参与个人完成度（D3 = 仅展示）。
// - 总数来自存档区域计数器或 100% 参考存档的类别才显示 `已收/总数`；其余只显示
//   已观察数，并标「参考数未知」，不拿目录条目数冒充分母。
// - 证据来源：
//   * strongboxes：`research/save-inspector/data/region_counter_candidates.json`
//     的 5 个 Strongboxes 计数器（合计 8），
//     `research/game-data/validate_region_counters.py` 逐行对账通过；
//   * explorer_backpacks / archivist_maps / crypt_entrances：两个 100% 参考存档
//     （`reference_sets.json` 的 `source_save_hashes`）分别观察到 15/15、19/19、9/9；
//   * DLC：NG+ 全 DLC 100% 参考存档观察到 42/42（7 个合集合计）；
//   * gym_training / test_items / croft_manor_extra：不属于主线收集品，
//     没有参考集合，也不建议当成完成度指标。

export type OptionalReferenceStatus = "verified" | "unknown" | "not_applicable";

/** 已验证总数的来源：区域计数器，或 100% 参考存档。 */
export type OptionalReferenceBasis = "region_counter" | "reference_save";

export interface OptionalReference {
  status: OptionalReferenceStatus;
  /** 已验证总数的来源类型；未知/不适用时省略。 */
  basis?: OptionalReferenceBasis;
  /** 已验证总数；`status = verified` 时必填。 */
  verifiedTotal?: number;
  /** 已对账的存档区域计数器键；`basis = region_counter` 时给出。 */
  counterKey?: string;
  /** 开发者可读的依据；不直接展示给用户。 */
  source: string;
}

export const OPTIONAL_REFERENCES: Record<string, OptionalReference> = {
  strongboxes: {
    status: "verified",
    basis: "region_counter",
    verifiedTotal: 8,
    counterKey: "Strongboxes",
    source: "5 个存档区域计数器（合计 8）；validate_region_counters.py 对账通过",
  },
  explorer_backpacks: {
    status: "verified",
    basis: "reference_save",
    verifiedTotal: 15,
    source:
      "data/catalog/optional_reference_evidence.json：两个 100% 参考存档（e57947b1… / 6d9b468e…）均观察到 15/15",
  },
  archivist_maps: {
    status: "verified",
    basis: "reference_save",
    verifiedTotal: 19,
    source:
      "data/catalog/optional_reference_evidence.json：两个 100% 参考存档（e57947b1… / 6d9b468e…）均观察到 19/19",
  },
  crypt_entrances: {
    status: "verified",
    basis: "reference_save",
    verifiedTotal: 9,
    source:
      "data/catalog/optional_reference_evidence.json：两个 100% 参考存档（e57947b1… / 6d9b468e…）均观察到 9/9",
  },
  gym_training: {
    status: "not_applicable",
    source: "训练场记录；不计入收集品",
  },
  test_items: {
    status: "not_applicable",
    source: "测试项；不计入收集品",
  },
  croft_manor_extra: {
    status: "not_applicable",
    source: "克劳馥庄园额外记录；该区域没有存档计数器",
  },
};

/** DLC 故事条目总数由 NG+ 全 DLC 100% 参考存档验证。 */
export const DLC_REFERENCE = {
  status: "verified",
  verifiedTotal: 42,
  source:
    "data/catalog/optional_reference_evidence.json：NG+ 全 DLC 100% 参考存档（6d9b468e…）观察到 42/42；7 个合集合计一致",
} as const;

/** 未知类别按 `unknown` 处理，避免把目录条目数当成已验证分母。 */
export function optionalReferenceStatus(id: string): OptionalReferenceStatus {
  return OPTIONAL_REFERENCES[id]?.status ?? "unknown";
}

/** 已验证总数；未知/不适用类别返回 `null`。 */
export function optionalReferenceTotal(id: string): number | null {
  return OPTIONAL_REFERENCES[id]?.verifiedTotal ?? null;
}

/** 已验证总数的来源类型；未知/不适用类别返回 `null`。 */
export function optionalReferenceBasis(id: string): OptionalReferenceBasis | null {
  return OPTIONAL_REFERENCES[id]?.basis ?? null;
}
