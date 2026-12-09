# När åker jag hem?

```mermaid
graph TD;
    subgraph När åker jag hem?
    end

    10[Har du ett diplom?]-->|Ja|11[Klockan tretton];
    10-->|Nej|20;
    20[Är du med i ett lag?]-->|Nej|21[Klockan tolv];
    20-->|Ja|30;
    30[Får du stanna till klockan tretton för din lagledare?]-->|Nej|31[Klockan tolv];
    30-->|Ja|40[Klockan tretton];
```
