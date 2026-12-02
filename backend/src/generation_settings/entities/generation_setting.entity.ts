import {
  Entity,
  PrimaryGeneratedColumn,
  Column,
  CreateDateColumn,
  UpdateDateColumn,
  Index,
} from 'typeorm';

@Entity('generation_settings')
@Index(['school_year', 'semester'], { unique: true })
export class GenerationSetting {
  @PrimaryGeneratedColumn()
  id: number;

  // School Year Configuration
  @Column({ length: 20 })
  school_year: string;

  @Column({ type: 'int' })
  semester: number;

  // Scheduling Time
  @Column({ type: 'int', default: 7 })
  start_hour: number;

  @Column({ type: 'int', default: 21 })
  end_hour: number;

  @Column({ type: 'json' })
  allowed_days: string[];

  // Scheduling Distribution
  @Column({ type: 'float', default: 0.7 })
  target_face_to_face_percentage: number;

  @Column({ type: 'float', default: 0.3 })
  online_percentage: number;

  // Branch IDs
  // Branch IDs
  @Column({ type: 'int', nullable: true, default: 1 })
  main_branch_id: number | null;

  @Column({ type: 'int', nullable: true, default: 5 })
  samal_branch_id: number | null;

  @Column({ type: 'int', nullable: true, default: 6 })
  dapecol_branch_id: number | null;

  // Institute IDs
  @Column({ type: 'int', nullable: true, default: 63 })
  iaas_institute_id: number | null;

  @Column({ type: 'boolean', default: true })
  is_active: boolean;

  // Timestamps
  @CreateDateColumn()
  created_at: Date;

  @UpdateDateColumn()
  updated_at: Date;
}
