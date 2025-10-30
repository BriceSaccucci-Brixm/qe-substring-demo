// Original pipeline
[
  {
    $match: {
      $expr: {
        $and: [
          {
            $encStrStartsWith: {
              input: "$lastName",
              prefix: "simp"
            }
          },
          {
            $encStrContains: {
              input: "$notes",
              substring: "spring"
            }
          }
        ]
      },
      dateOfBirth: {
        $gte: new Date("1980-01-01"),
        $lt: new Date("1981-01-01")
      }
    }
  },
  { 
    $project: { 
      __safeContent__: 0, 
      _id: 0 
    } 
  }
]

// Simplified version 1: Using ISODate for cleaner date syntax
[
  {
    $match: {
      $expr: {
        $and: [
          { $encStrStartsWith: { input: "$lastName", prefix: "simp" } },
          { $encStrContains: { input: "$notes", substring: "spring" } }
        ]
      },
      dateOfBirth: {
        $gte: ISODate("1980-01-01"),
        $lt: ISODate("1981-01-01")
      }
    }
  },
  { $project: { __safeContent__: 0, _id: 0 } }
]

// Simplified version 2: If you can move dateOfBirth into $expr (depends on your use case)
[
  {
    $match: {
      $expr: {
        $and: [
          { $encStrStartsWith: { input: "$lastName", prefix: "simp" } },
          { $encStrContains: { input: "$notes", substring: "spring" } },
          { $gte: ["$dateOfBirth", ISODate("1980-01-01")] },
          { $lt: ["$dateOfBirth", ISODate("1981-01-01")] }
        ]
      }
    }
  },
  { $project: { __safeContent__: 0, _id: 0 } }
]

// Most readable version (recommended)
[
  {
    $match: {
      $and: [
        {
          $expr: {
            $and: [
              { $encStrStartsWith: { input: "$lastName", prefix: "simp" } },
              { $encStrContains: { input: "$notes", substring: "spring" } }
            ]
          }
        },
        {
          dateOfBirth: {
            $gte: ISODate("1980-01-01"),
            $lt: ISODate("1981-01-01")
          }
        }
      ]
    }
  },
  { $project: { __safeContent__: 0, _id: 0 } }
]